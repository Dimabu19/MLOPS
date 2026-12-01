data "aws_availability_zones" "regional" {
  state = "available"
  filter {
    name   = "zone-type"
    values = ["availability-zone"]
  }
}
resource "aws_vpc" "class" {
  cidr_block           = "10.82.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags                 = { Name = local.project }
}
resource "aws_internet_gateway" "class" {
  vpc_id = aws_vpc.class.id
}
resource "aws_subnet" "public" {
  count             = 2
  vpc_id            = aws_vpc.class.id
  availability_zone = data.aws_availability_zones.regional.names[count.index]
  cidr_block        = cidrsubnet(aws_vpc.class.cidr_block, 8, count.index)
  tags              = { Name = "${local.project}-public-${count.index + 1}" }
}
resource "aws_route_table" "public" {
  vpc_id = aws_vpc.class.id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.class.id
  }
}
resource "aws_route_table_association" "public" {
  count          = 2
  subnet_id      = aws_subnet.public[count.index].id
  route_table_id = aws_route_table.public.id
}

resource "aws_security_group" "alb" {
  name   = "${local.project}-alb"
  vpc_id = aws_vpc.class.id
}
resource "aws_security_group" "task" {
  name   = "${local.project}-task"
  vpc_id = aws_vpc.class.id
}
resource "aws_vpc_security_group_ingress_rule" "instructor" {
  security_group_id = aws_security_group.alb.id
  cidr_ipv4         = var.instructor_cidr
  ip_protocol       = "tcp"
  from_port         = 80
  to_port           = 80
}
resource "aws_vpc_security_group_egress_rule" "to_task" {
  security_group_id            = aws_security_group.alb.id
  referenced_security_group_id = aws_security_group.task.id
  ip_protocol                  = "tcp"
  from_port                    = 8000
  to_port                      = 8000
}
resource "aws_vpc_security_group_ingress_rule" "from_alb" {
  security_group_id            = aws_security_group.task.id
  referenced_security_group_id = aws_security_group.alb.id
  ip_protocol                  = "tcp"
  from_port                    = 8000
  to_port                      = 8000
}
resource "aws_vpc_security_group_egress_rule" "task_https" {
  security_group_id = aws_security_group.task.id
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "tcp"
  from_port         = 443
  to_port           = 443
}
