# -----------------------------------------------
# Security Group – Allow HTTP (80) and SSH (22)
# -----------------------------------------------
resource "aws_security_group" "nginx_sg" {
  name        = "${var.environment}-nginx-sg"
  description = "Allow HTTP and SSH inbound traffic"

  # HTTP
  ingress {
    description = "Allow HTTP"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # SSH
  ingress {
    description = "Allow SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.vpc_cidr]
  }

  # Kubernetes API (for GitHub Actions to deploy via kubectl)
  ingress {
    description = "Allow Kubernetes API"
    from_port   = 8443
    to_port     = 8443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # NodePort for Node.js app
  ingress {
    description = "Allow NodePort access"
    from_port   = 30080
    to_port     = 30080
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Allow all outbound traffic
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name        = "${var.environment}-nginx-sg"
    Environment = var.environment
  }
}

# -----------------------------------------------
# EC2 Instance – Nginx Web Server
# -----------------------------------------------
resource "aws_instance" "nginx_server" {
  ami                    = var.ami_id
  instance_type          = var.instance_type
  key_name               = var.key_name
  vpc_security_group_ids = [aws_security_group.nginx_sg.id]

  user_data = <<-EOF
    #!/bin/bash
    set -e

    # -----------------------------------------------
    # 1. Update packages and install Nginx
    # -----------------------------------------------
    yum update -y
    yum install -y nginx

    # Create custom webpage
    cat > /usr/share/nginx/html/index.html <<'HTML'
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Terraform Deployed App</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100vh;
                margin: 0;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: #fff;
            }
            .container {
                text-align: center;
                background: rgba(255, 255, 255, 0.1);
                padding: 3rem 4rem;
                border-radius: 16px;
                backdrop-filter: blur(10px);
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
            }
            h1 { font-size: 2.5rem; margin-bottom: 0.5rem; }
            p  { font-size: 1.2rem; opacity: 0.9; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Deployed via Terraform.</h1>
            <p>Nginx is running on AWS EC2</p>
        </div>
    </body>
    </html>
    HTML

    # Start and enable Nginx
    systemctl start nginx
    systemctl enable nginx

    # -----------------------------------------------
    # 2. Install Docker
    # -----------------------------------------------
    yum install -y docker
    systemctl start docker
    systemctl enable docker
    usermod -aG docker ec2-user

    # -----------------------------------------------
    # 3. Install kubectl
    # -----------------------------------------------
    curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
    install kubectl /usr/local/bin/kubectl
    rm -f kubectl

    # -----------------------------------------------
    # 4. Install Minikube
    # -----------------------------------------------
    curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
    install minikube-linux-amd64 /usr/local/bin/minikube
    rm -f minikube-linux-amd64

    # -----------------------------------------------
    # 5. Start Minikube (as ec2-user, not root)
    # -----------------------------------------------
    sudo -u ec2-user bash -c 'minikube start --cpus=2 --memory=3072 --driver=docker'
  EOF

  tags = {
    Name        = "${var.environment}-${var.instance_name}"
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}
