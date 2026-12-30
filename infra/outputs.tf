output "bucket" {
  value = aws_s3_bucket.dados.id
}

output "papel_lambda" {
  value = aws_iam_role.lambda.name
}

output "funcao_acesso_negado" {
  value = aws_lambda_function.acesso_negado.function_name
}

output "grupo_logs" {
  value = aws_cloudwatch_log_group.lambda.name
}

output "banco" {
  value = aws_glue_catalog_database.dados.name
}

output "workgroup" {
  value = aws_athena_workgroup.dados.name
}
