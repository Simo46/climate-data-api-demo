# Data source per AMI Amazon Linux 2023 (free tier)
data "aws_ami" "amazon_linux" {
  most_recent = true
  owners      = ["amazon"]

  filter {
    name   = "name"
    values = ["al2023-ami-*-x86_64"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

# Key pair per SSH
resource "aws_key_pair" "deployer" {
  key_name   = "climate-data-api-demo-key"
  public_key = file(var.ssh_public_key_path)
}

# EC2 Instance per API Service
resource "aws_instance" "api" {
  ami           = data.aws_ami.amazon_linux.id
  instance_type = "t3.micro" # Free tier eligible
  key_name      = aws_key_pair.deployer.key_name

  subnet_id                   = aws_subnet.public.id
  vpc_security_group_ids      = [aws_security_group.api.id]
  associate_public_ip_address = true

  # Root volume - 30GB (free tier allows up to 30GB)
  root_block_device {
    volume_size           = 30
    volume_type           = "gp3"
    encrypted             = true
    delete_on_termination = true
  }

  # User data script - Installa Docker e avvia API container
  user_data = <<-EOF
    #!/bin/bash
    set -e

    # Update system
    dnf update -y

    # Install Docker
    dnf install -y docker
    systemctl start docker
    systemctl enable docker

    # Add ec2-user to docker group
    usermod -aG docker ec2-user

    # Install Docker Compose
    curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose

    # Create app directory
    mkdir -p /home/ec2-user/app

    # TODO: Pull and run your API container
    # docker run -d -p 8000:8000 --name api your-dockerhub/climate-api:latest

    echo "Docker installed successfully" > /home/ec2-user/docker-ready.txt
  EOF

  tags = {
    Name        = "${var.project_name}-api"
    Environment = var.environment
    ManagedBy   = "Terraform"
    Service     = "api"
  }
}

# EC2 Instance per ML Service
resource "aws_instance" "ml" {
  ami           = data.aws_ami.amazon_linux.id
  instance_type = "t3.micro" # Free tier eligible
  key_name      = aws_key_pair.deployer.key_name

  subnet_id                   = aws_subnet.public.id
  vpc_security_group_ids      = [aws_security_group.ml.id]
  associate_public_ip_address = true

  # Root volume - 30GB (free tier allows up to 30GB)
  root_block_device {
    volume_size           = 30
    volume_type           = "gp3"
    encrypted             = true
    delete_on_termination = true
  }

  # User data script - Installa Docker e avvia ML container
  user_data = <<-EOF
    #!/bin/bash
    set -e

    # Update system
    dnf update -y

    # Install Docker
    dnf install -y docker
    systemctl start docker
    systemctl enable docker

    # Add ec2-user to docker group
    usermod -aG docker ec2-user

    # Install Docker Compose
    curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose

    # Create app directory
    mkdir -p /home/ec2-user/app

    # TODO: Pull and run your ML container
    # docker run -d -p 8001:8001 --name ml-service your-dockerhub/climate-ml:latest

    echo "Docker installed successfully" > /home/ec2-user/docker-ready.txt
  EOF

  tags = {
    Name        = "${var.project_name}-ml"
    Environment = var.environment
    ManagedBy   = "Terraform"
    Service     = "ml"
  }
}

# Security Group per ML Service (separato da API)
resource "aws_security_group" "ml" {
  name        = "${var.project_name}-ml-sg"
  description = "Security group for ML service"
  vpc_id      = aws_vpc.main.id

  # ML Service - Porta 8001
  ingress {
    from_port   = 8001
    to_port     = 8001
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "ML service"
  }

  # SSH
  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "SSH for management"
  }

  # Outbound - tutto permesso
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
    description = "Allow all outbound"
  }

  tags = {
    Name        = "${var.project_name}-ml-sg"
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}
