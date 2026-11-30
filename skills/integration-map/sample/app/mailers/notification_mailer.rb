class NotificationMailer < ApplicationMailer
  default from: "powiadomienia@kancelaria.example"

  def faktura_wystawiona(faktura)
    @faktura = faktura
    mail(to: faktura.klient.email, subject: "Nowa faktura #{faktura.numer}")
  end
end
