# Roda sem conta AWS: `terraform test`.
mock_provider "aws" {
  mock_resource "aws_s3_bucket" {
    defaults = { id = "bucket-teste", arn = "arn:aws:s3:::bucket-teste" }
  }
  mock_resource "aws_iam_role" {
    defaults = { arn = "arn:aws:iam::000000000000:role/teste" }
  }
  mock_resource "aws_cloudwatch_log_group" {
    defaults = { arn = "arn:aws:logs:us-east-1:000000000000:log-group:teste" }
  }
  mock_resource "aws_lambda_function" {
    defaults = { arn = "arn:aws:lambda:us-east-1:000000000000:function:teste" }
  }
  mock_data "aws_caller_identity" {
    defaults = { account_id = "000000000000" }
  }
}

run "politica_minima" {
  assert {
    condition = alltrue([
      for s in jsondecode(aws_iam_role_policy.lambda.policy).Statement :
      alltrue([for a in flatten([s.Action]) : !strcontains(a, "*")]) &&
      alltrue([for r in flatten([s.Resource]) : r != "*"])
    ])
    error_message = "A política não pode ter ação ou recurso curinga."
  }

  assert {
    condition = alltrue([
      for s in jsondecode(aws_iam_role_policy.lambda.policy).Statement :
      !contains(flatten([s.Action]), "s3:DeleteObject") || s.Resource == "arn:aws:s3:::bucket-teste/trusted/chunks/*"
    ])
    error_message = "A função só pode apagar objetos de trusted/chunks/."
  }

  assert {
    condition     = aws_s3_bucket_notification.raw.lambda_function[0].filter_prefix == "raw/"
    error_message = "O evento precisa ficar restrito a raw/, ou a função dispara a si mesma."
  }
}
