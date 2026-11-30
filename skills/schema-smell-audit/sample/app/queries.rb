# Zapytania używane przez aplikację (wyciąg).
class Raporty
  def sprawy_klienta(klient_id)
    Sprawa.where(klient_id: klient_id).order(:created_at)
  end

  def po_sygnaturze(sygnatura)
    Sprawa.find_by(sygnatura: sygnatura)
  end

  def faktury_okres(klient_id, od, do_)
    Faktura.where(klient_id: klient_id, data_wystawienia: od..do_)
  end

  def abonent(login)
    Abonent.find_by(login: login)
  end
end
