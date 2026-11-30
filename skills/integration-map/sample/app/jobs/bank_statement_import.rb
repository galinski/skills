# Codzienny import wyciągów bankowych MT940 z SFTP banku.
require "net/sftp"

class BankStatementImport
  def perform
    cfg = YAML.load_file(Rails.root.join("config/integrations.yml"))["bank_sftp"]
    Net::SFTP.start(cfg["host"], cfg["user"], password: cfg["password"]) do |sftp|
      sftp.dir.glob("/out", "*.mt940").each do |entry|
        data = sftp.download!("/out/#{entry.name}")
        Mt940.parse(data).each { |tx| match_payment(tx) }
      end
    end
  end

  def match_payment(tx)
    numer = tx.title[/FV\/\d+\/\d{4}/]
    faktura = Faktura.find_by(numer: numer) if numer
    faktura ||= Faktura.joins(:klient).where(klienci: { nazwa: tx.counterparty_name }).order(:created_at).last
    faktura&.update!(status: "oplacona", oplacona_at: tx.booked_on)
  end
end
