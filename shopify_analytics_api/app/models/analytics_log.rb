class AnalyticsLog < ApplicationRecord
  validates :store_id, :question, presence: true
  
  enum status: {
    processing: 'processing',
    completed: 'completed',
    failed: 'failed'
  }
end