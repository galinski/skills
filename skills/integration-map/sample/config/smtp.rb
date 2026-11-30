Rails.application.config.action_mailer.smtp_settings = {
  address: "smtp.example.com",
  port: 587,
  user_name: "powiadomienia@kancelaria.example",
  password: ENV["SMTP_PASSWORD"],
  enable_starttls_auto: true
}
