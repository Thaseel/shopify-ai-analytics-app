Rails.application.routes.draw do
  # Simple UI for asking questions
  get '/ask', to: 'pages#ask'
  root 'pages#ask'

  namespace :api do
    namespace :v1 do
      post '/questions', to: 'questions#create'
      get '/health', to: 'health#check'
    end
  end
end