Rails.application.routes.draw do
  post "/webhooks/helpdesk", to: "webhooks/helpdesk#create"

  namespace :api do
    namespace :v1 do
      get "/klienci/:id", to: "klienci#show"   # portal klienta czyta status
    end
  end
end
