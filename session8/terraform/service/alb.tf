resource "aws_lb" "api" {
  name               = "${local.project}-api"
  load_balancer_type = "application"
  internal           = false
  subnets            = aws_subnet.public[*].id
  security_groups    = [aws_security_group.alb.id]
  depends_on         = [aws_internet_gateway.class]
}
resource "aws_lb_target_group" "api" {
  name        = "${local.project}-api"
  port        = 8000
  protocol    = "HTTP"
  vpc_id      = aws_vpc.class.id
  target_type = "ip"
  health_check {
    path                = "/health"
    matcher             = "200"
    interval            = 15
    timeout             = 5
    healthy_threshold   = 2
    unhealthy_threshold = 2
  }
  deregistration_delay = 15
}
resource "aws_lb_listener" "api" {
  load_balancer_arn = aws_lb.api.arn
  port              = 80
  protocol          = "HTTP"
  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.api.arn
  }
}
