locals {
  projeto = "desafio1-fde"
  raiz    = "${path.module}/.."

  # Layer pública da AWS com pandas e pyarrow (AWS SDK for pandas 3.19.0).
  layer_pandas = "arn:aws:lambda:us-east-1:336392948345:layer:AWSSDKPandas-Python313-Arm64:18"

  colunas_documentos = [
    ["doc_id", "string"],
    ["titulo", "string"],
    ["area_responsavel", "string"],
    ["vigencia_inicio", "date"],
    ["versao", "string"],
    ["status", "string"],
    ["arquivo", "string"],
  ]
}

data "aws_caller_identity" "atual" {}

# --- Bucket e zonas -------------------------------------------------------------------------------

resource "aws_s3_bucket" "dados" {
  bucket_prefix = "${local.projeto}-"
  force_destroy = true
}

resource "aws_s3_bucket_public_access_block" "dados" {
  bucket                  = aws_s3_bucket.dados.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Objetos vazios que fazem as três zonas aparecerem como pastas no console.
resource "aws_s3_object" "zona" {
  for_each = toset(["raw", "trusted", "refined"])
  bucket   = aws_s3_bucket.dados.id
  key      = "${each.key}/"
}

# --- Papel da Lambda ------------------------------------------------------------------------------

resource "aws_cloudwatch_log_group" "lambda" {
  name              = "/aws/lambda/${local.projeto}"
  retention_in_days = 7
}

resource "aws_iam_role" "lambda" {
  name = "${local.projeto}-lambda"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRole"
      Principal = { Service = "lambda.amazonaws.com" }
    }]
  })
}

resource "aws_iam_role_policy" "lambda" {
  name = "minimo-necessario"
  role = aws_iam_role.lambda.id
  policy = templatefile("${path.module}/politica-lambda.json.tftpl", {
    bucket_arn    = aws_s3_bucket.dados.arn
    log_group_arn = aws_cloudwatch_log_group.lambda.arn
  })
}

# --- Funções Lambda -------------------------------------------------------------------------------

data "archive_file" "ingestao" {
  type        = "zip"
  output_path = "${path.module}/build/ingestao.zip"

  dynamic "source" {
    for_each = {
      "ingestao.py"            = "src/ingestao.py"
      "regras.py"              = "src/regras.py"
      "assistente/__init__.py" = "assistente/__init__.py"
      "assistente/chunking.py" = "assistente/chunking.py"
    }
    content {
      filename = source.key
      content  = file("${local.raiz}/${source.value}")
    }
  }
}

resource "aws_lambda_function" "ingestao" {
  function_name    = "${local.projeto}-ingestao"
  role             = aws_iam_role.lambda.arn
  runtime          = "python3.13"
  architectures    = ["arm64"]
  handler          = "ingestao.handler"
  filename         = data.archive_file.ingestao.output_path
  source_code_hash = data.archive_file.ingestao.output_base64sha256
  layers           = [local.layer_pandas]
  memory_size      = 512
  timeout          = 60

  logging_config {
    log_format = "Text"
    log_group  = aws_cloudwatch_log_group.lambda.name
  }

  depends_on = [aws_iam_role_policy.lambda]
}

data "archive_file" "acesso_negado" {
  type        = "zip"
  output_path = "${path.module}/build/acesso_negado.zip"

  source {
    filename = "acesso_negado.py"
    content  = file("${local.raiz}/src/acesso_negado.py")
  }
}

resource "aws_lambda_function" "acesso_negado" {
  function_name    = "${local.projeto}-acesso-negado"
  role             = aws_iam_role.lambda.arn
  runtime          = "python3.13"
  architectures    = ["arm64"]
  handler          = "acesso_negado.handler"
  filename         = data.archive_file.acesso_negado.output_path
  source_code_hash = data.archive_file.acesso_negado.output_base64sha256
  timeout          = 15

  environment {
    variables = { BUCKET = aws_s3_bucket.dados.id }
  }

  logging_config {
    log_format = "Text"
    log_group  = aws_cloudwatch_log_group.lambda.name
  }

  depends_on = [aws_iam_role_policy.lambda]
}

# --- Evento do S3 ---------------------------------------------------------------------------------

resource "aws_lambda_permission" "s3" {
  statement_id   = "PermitirEventoDoS3"
  action         = "lambda:InvokeFunction"
  function_name  = aws_lambda_function.ingestao.function_name
  principal      = "s3.amazonaws.com"
  source_arn     = aws_s3_bucket.dados.arn
  source_account = data.aws_caller_identity.atual.account_id
}

resource "aws_s3_bucket_notification" "raw" {
  bucket = aws_s3_bucket.dados.id

  # O filtro em raw/ impede que a gravação em trusted/ dispare a função de novo.
  lambda_function {
    lambda_function_arn = aws_lambda_function.ingestao.arn
    events              = ["s3:ObjectCreated:*"]
    filter_prefix       = "raw/"
  }

  depends_on = [aws_lambda_permission.s3, aws_s3_object.zona]
}

# --- Catálogo e Athena ----------------------------------------------------------------------------

resource "aws_glue_catalog_database" "dados" {
  name = replace(local.projeto, "-", "_")
}

resource "aws_glue_catalog_table" "documentos" {
  database_name = aws_glue_catalog_database.dados.name
  name          = "documentos"
  table_type    = "EXTERNAL_TABLE"
  parameters    = { classification = "parquet" }

  storage_descriptor {
    location      = "s3://${aws_s3_bucket.dados.id}/trusted/documentos/"
    input_format  = "org.apache.hadoop.hive.ql.io.parquet.MapredParquetInputFormat"
    output_format = "org.apache.hadoop.hive.ql.io.parquet.MapredParquetOutputFormat"

    ser_de_info {
      serialization_library = "org.apache.hadoop.hive.ql.io.parquet.serde.ParquetHiveSerDe"
    }

    dynamic "columns" {
      for_each = local.colunas_documentos
      content {
        name = columns.value[0]
        type = columns.value[1]
      }
    }
  }
}

resource "aws_glue_catalog_table" "chunks" {
  database_name = aws_glue_catalog_database.dados.name
  name          = "chunks"
  table_type    = "EXTERNAL_TABLE"

  # Partition projection: o Athena deduz as partições destes valores, sem crawler nem MSCK REPAIR.
  parameters = {
    classification             = "parquet"
    "projection.enabled"       = "true"
    "projection.status.type"   = "enum"
    "projection.status.values" = "vigente,revogada"
  }

  partition_keys {
    name = "status"
    type = "string"
  }

  storage_descriptor {
    location      = "s3://${aws_s3_bucket.dados.id}/trusted/chunks/"
    input_format  = "org.apache.hadoop.hive.ql.io.parquet.MapredParquetInputFormat"
    output_format = "org.apache.hadoop.hive.ql.io.parquet.MapredParquetOutputFormat"

    ser_de_info {
      serialization_library = "org.apache.hadoop.hive.ql.io.parquet.serde.ParquetHiveSerDe"
    }

    dynamic "columns" {
      for_each = ["doc_id", "secao", "texto"]
      content {
        name = columns.value
        type = "string"
      }
    }
  }
}

resource "aws_athena_workgroup" "dados" {
  name          = local.projeto
  force_destroy = true

  configuration {
    # Trava de custo: cancela qualquer consulta que tente ler mais de 10 MB.
    bytes_scanned_cutoff_per_query     = 10485760
    publish_cloudwatch_metrics_enabled = false

    result_configuration {
      output_location = "s3://${aws_s3_bucket.dados.id}/athena-results/"
    }
  }
}
