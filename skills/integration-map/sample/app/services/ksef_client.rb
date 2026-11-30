# Wysyłka faktur do KSeF (Krajowy System e-Faktur).
require "net/http"
require "json"

class KsefClient
  HOST = "https://ksef.example/api/online"

  def send_invoice(faktura)
    uri = URI("#{HOST}/Invoice/Send")
    req = Net::HTTP::Post.new(uri, "Content-Type" => "application/xml",
                                   "SessionToken" => ENV.fetch("KSEF_TOKEN"))
    req.body = faktura.to_fa3_xml
    res = Net::HTTP.start(uri.host, uri.port, use_ssl: true, read_timeout: 30) { |h| h.request(req) }
    faktura.update!(ksef_numer: JSON.parse(res.body)["ksefReferenceNumber"])
  end

  # Kontrahent po stronie KSeF jest identyfikowany wyłącznie NIP-em z faktury.
  def nabywca_nip(faktura)
    faktura.klient.nip.to_s.delete("-")
  end
end
