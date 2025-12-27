class CreateAnalyticsLogs < ActiveRecord::Migration[7.0]
  def change
    create_table :analytics_logs do |t|
      t.string :store_id, null: false
      t.text :question, null: false
      t.text :response
      t.string :status, default: 'processing'
      
      t.timestamps
    end
    
    add_index :analytics_logs, :store_id
    add_index :analytics_logs, :status
  end
end