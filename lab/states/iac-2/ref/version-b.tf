  rule {
    api_groups = [""]
    resources  = ["pods", "secrets"]
    verbs      = ["get", "list"]
  }
}
