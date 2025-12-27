module Api
  module V1
    class HealthController < ApplicationController
      def check
        render json: { status: 'healthy', timestamp: Time.current }
      end
    end
  end
end