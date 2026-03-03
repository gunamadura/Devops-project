# Production environment variables
aws_region    = "us-east-1"
instance_type = "t2.micro"
ami_id        = "ami-0c02fb55956c7d316"
key_name      = "my-prod-key"
environment   = "prod"
instance_name = "nginx-web-server"
vpc_cidr      = "10.0.0.0/16" # Restrict SSH to VPC CIDR in production
