require "rails_helper"

RSpec.describe Ksef::Client do
  it "sends an invoice and stores the KSeF number" do
    stub_request(:post, "https://ksef.example.test/api/online/Invoice/Send")
      .to_return(status: 200, body: { elementReferenceNumber: "20261015-SE-ABC123" }.to_json)

    result = described_class.new(token: "test").send_invoice("<Faktura/>")

    expect(result.reference).to eq("20261015-SE-ABC123")
  end
end
