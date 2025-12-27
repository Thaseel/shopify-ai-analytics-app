module Api
  module V1
    class QuestionsController < ApplicationController
      before_action :validate_input

      def create
        begin
          log = AnalyticsLog.create!(
            store_id: params[:store_id],
            question: params[:question],
            status: 'processing'
          )

          response = forward_to_ai_service

        if response.is_a?(Hash) && (response['error'] || response[:error])
          log.update!(status: 'failed', response: response.to_json)
          render json: response, status: :service_unavailable
        else
          log.update!(status: 'completed', response: response.to_json)
          render json: response
        end
        rescue => e
          render json: { 
            error: "Failed to process question",
            message: e.message 
          }, status: :internal_server_error
        end
      end

      private

      def validate_input
        unless params[:store_id].present?
          render json: { error: 'store_id is required' }, status: :bad_request
          return
        end
        
        unless params[:question].present?
          render json: { error: 'question is required' }, status: :bad_request
          return
        end
      end

      def forward_to_ai_service
        ai_service_url = ENV['AI_SERVICE_URL'] || 'http://localhost:8000'
        
        payload = {
          store_id: params[:store_id],
          question: params[:question]
        }

        begin
          response = HTTParty.post(
            "#{ai_service_url}/api/v1/analyze",
            body: payload.to_json,
            headers: {
              'Content-Type' => 'application/json',
              'Accept' => 'application/json'
            },
            timeout: 30
          )

          if response.success?
            JSON.parse(response.body)
          else
            {
              answer: "Sorry, I encountered an error processing your question. Please try again.",
              confidence: "low",
              error: response.body
            }
          end
        rescue StandardError => e
          Rails.logger.error("AI service request failed: #{e.class} #{e.message}")
          {
            answer: "Sorry, I encountered an error processing your question. Please try again.",
            confidence: "low",
            error: e.message
          }
        end
      end
    end
  end
end