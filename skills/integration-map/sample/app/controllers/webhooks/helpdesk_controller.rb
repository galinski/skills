# Helpdesk wysyła zdarzenia o zgłoszeniach klientów.
module Webhooks
  class HelpdeskController < ApplicationController
    skip_before_action :verify_authenticity_token

    def create
      klient = Klient.find_by(email: params[:requester_email])
      return head :ok unless klient

      klient.update!(status: params[:customer_status])
      head :ok
    end
  end
end
