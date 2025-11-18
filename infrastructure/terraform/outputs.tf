output "vpc_id" {
  description = "ID of the VPC"
  value       = aws_vpc.main.id
}

output "public_subnet_id" {
  description = "ID of the public subnet"
  value       = aws_subnet.public.id
}

output "security_group_id" {
  description = "ID of the API security group"
  value       = aws_security_group.api.id
}

output "api_instance_id" {
  description = "ID of the API EC2 instance"
  value       = aws_instance.api.id
}

output "api_public_ip" {
  description = "Public IP of the API EC2 instance"
  value       = aws_instance.api.public_ip
}

output "ml_instance_id" {
  description = "ID of the ML EC2 instance"
  value       = aws_instance.ml.id
}

output "ml_public_ip" {
  description = "Public IP of the ML EC2 instance"
  value       = aws_instance.ml.public_ip
}

output "api_ssh_command" {
  description = "SSH command to connect to API instance"
  value       = "ssh -i ~/.ssh/climate-data-api-demo-key ec2-user@${aws_instance.api.public_ip}"
}

output "ml_ssh_command" {
  description = "SSH command to connect to ML instance"
  value       = "ssh -i ~/.ssh/climate-data-api-demo-key ec2-user@${aws_instance.ml.public_ip}"
}
