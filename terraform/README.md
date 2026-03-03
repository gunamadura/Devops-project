# Task 1 – Infrastructure as Code (Terraform)

Provisions an AWS EC2 instance running Nginx with a custom "Deployed via Terraform" webpage.

## Architecture

- **EC2 Instance** – Amazon Linux 2, bootstrapped with Nginx via `user_data`
- **Security Group** – Allows inbound HTTP (80) and SSH (22)
- **Custom Webpage** – Displays "Deployed via Terraform."

## Prerequisites

- [Terraform ≥ 1.0](https://developer.hashicorp.com/terraform/downloads)
- AWS CLI configured (`aws configure`)
- An existing EC2 key pair in your target region

## Usage

```bash
# Initialise Terraform
cd terraform
terraform init

# Preview changes (dev)
terraform plan -var-file="dev.tfvars"

# Apply (dev)
terraform apply -var-file="dev.tfvars"

# Apply (prod)
terraform apply -var-file="prod.tfvars"

# Destroy
terraform destroy -var-file="dev.tfvars"
```

## Variables

| Variable        | Description                        | Default              |
|-----------------|------------------------------------|----------------------|
| `aws_region`    | AWS region                         | `us-east-1`          |
| `instance_type` | EC2 instance type                  | `t2.micro`           |
| `ami_id`        | AMI ID (Amazon Linux 2)            | `ami-0c02fb55956c7d316` |
| `key_name`      | SSH key pair name                  | `my-key-pair`        |
| `environment`   | Environment label (dev/prod)       | `dev`                |
| `instance_name` | Name tag for the instance          | `nginx-web-server`   |
| `vpc_cidr`      | CIDR for allowed SSH access        | `0.0.0.0/0`          |

## Outputs

| Output               | Description                      |
|----------------------|----------------------------------|
| `instance_id`        | EC2 Instance ID                  |
| `instance_public_ip` | Public IP of the instance        |
| `instance_public_dns`| Public DNS hostname              |
| `security_group_id`  | Security Group ID                |
| `web_url`            | URL to access the Nginx server   |
