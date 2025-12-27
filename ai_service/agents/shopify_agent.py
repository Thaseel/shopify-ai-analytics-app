import json
from typing import Dict, Any, Optional
from datetime import datetime

class ShopifyAnalyticsAgent:
    def __init__(self):
        self.llm = self._initialize_llm()
    
    def _initialize_llm(self):
        """Initialize a mock LLM for this assignment"""
        
        class MockLLM:
            def __call__(self, prompt: str) -> str:
                return self._generate_response(prompt)
            
            def _generate_response(self, prompt: str) -> str:
                prompt_lower = prompt.lower()
                
                # Inventory projection
                if "inventory" in prompt_lower and "reorder" in prompt_lower:
                    return json.dumps({
                        "intent": "inventory_projection",
                        "query_type": "sales_trend",
                        "time_frame": "30_days",
                        "aggregation": "daily_average",
                        "required_fields": ["product_title", "quantity", "created_at"]
                    })
                
                # Top products
                elif "top" in prompt_lower and "selling" in prompt_lower:
                    return json.dumps({
                        "intent": "top_products",
                        "query_type": "sales_ranking",
                        "time_frame": "7_days",
                        "limit": 5,
                        "sort_by": "quantity",
                        "required_fields": ["product_title", "quantity", "total_price"]
                    })
                
                # Stockout prediction
                elif "out of stock" in prompt_lower or "stockout" in prompt_lower:
                    return json.dumps({
                        "intent": "stockout_prediction",
                        "query_type": "inventory_health",
                        "time_frame": "7_days",
                        "threshold_days": 7,
                        "required_fields": ["product_title", "inventory_level", "quantity", "created_at"]
                    })
                
                # Default
                else:
                    return json.dumps({
                        "intent": "general_analytics",
                        "query_type": "summary_stats",
                        "time_frame": "30_days",
                        "required_fields": ["total_orders", "total_revenue", "avg_order_value"]
                    })
        
        return MockLLM()
    
    def generate_shopifyql(self, question: str) -> str:
        """Generate ShopifyQL query based on question"""
        prompt = f"""
        Convert this business question to a ShopifyQL query:
        Question: "{question}"
        
        Respond with ONLY the ShopifyQL query, no explanations.
        """
        
        llm_response = self.llm(prompt)
        
        try:
            data = json.loads(llm_response)
            
            # Generate actual ShopifyQL based on intent
            intent = data.get("intent", "general_analytics")
            
            if intent == "inventory_projection":
                return """
                SELECT 
                    product_title,
                    SUM(quantity) as total_sold_last_30_days,
                    AVG(quantity) as avg_daily_sales,
                    inventory_level
                FROM orders 
                WHERE created_at >= date_sub(now(), interval 30 day)
                GROUP BY product_id, product_title, inventory_level
                ORDER BY avg_daily_sales DESC
                LIMIT 10
                """
            
            elif intent == "top_products":
                return """
                SELECT 
                    product_title,
                    SUM(quantity) as total_quantity,
                    SUM(total_price) as total_revenue,
                    COUNT(DISTINCT order_id) as order_count
                FROM orders 
                WHERE created_at >= date_sub(now(), interval 7 day)
                GROUP BY product_id, product_title
                ORDER BY total_quantity DESC
                LIMIT 5
                """
            
            elif intent == "stockout_prediction":
                return """
                WITH daily_sales AS (
                    SELECT 
                        product_id,
                        DATE(created_at) as sale_date,
                        SUM(quantity) as daily_quantity
                    FROM orders
                    WHERE created_at >= date_sub(now(), interval 7 day)
                    GROUP BY product_id, DATE(created_at)
                )
                SELECT 
                    p.title as product_title,
                    p.inventory_quantity,
                    AVG(ds.daily_quantity) as avg_daily_sales,
                    p.inventory_quantity / NULLIF(AVG(ds.daily_quantity), 0) as days_until_stockout
                FROM daily_sales ds
                JOIN products p ON ds.product_id = p.id
                GROUP BY p.id, p.title, p.inventory_quantity
                HAVING days_until_stockout <= 7
                ORDER BY days_until_stockout ASC
                """
            
            else:
                return """
                SELECT 
                    COUNT(*) as total_orders,
                    SUM(total_price) as total_revenue,
                    AVG(total_price) as avg_order_value,
                    COUNT(DISTINCT customer_id) as unique_customers
                FROM orders 
                WHERE created_at >= date_sub(now(), interval 30 day)
                """
                
        except:
            # Fallback query
            return "SELECT * FROM orders LIMIT 10"
    
    def fetch_mock_data(self, query: str) -> Dict[str, Any]:
        """Fetch mock Shopify data based on query pattern"""
        query_lower = query.lower()
        
        if "inventory_projection" in query_lower or "avg_daily_sales" in query_lower:
            return {
                "product_title": "Premium Wireless Headphones",
                "total_sold_last_30_days": 315,
                "avg_daily_sales": 10.5,
                "inventory_level": 42,
                "time_period": "30 days",
                "reorder_recommendation": 74  # (10.5 * 7 * 1.2) - 42
            }
        
        elif "top_products" in query_lower or "total_quantity" in query_lower:
            return {
                "top_products": [
                    {"name": "Organic Cotton T-Shirt", "sales": 187, "revenue": 3740.00},
                    {"name": "Premium Wireless Headphones", "sales": 152, "revenue": 22800.00},
                    {"name": "Stainless Steel Water Bottle", "sales": 134, "revenue": 4020.00},
                    {"name": "Yoga Mat Premium", "sales": 89, "revenue": 3560.00},
                    {"name": "Smart Fitness Watch", "sales": 76, "revenue": 15200.00}
                ],
                "time_period": "7 days",
                "total_revenue": 49320.00
            }
        
        elif "stockout_prediction" in query_lower or "days_until_stockout" in query_lower:
            return {
                "at_risk_products": [
                    {"name": "Organic Cotton T-Shirt", "current_inventory": 15, "days_until_stockout": 2.1},
                    {"name": "Wireless Earbuds", "current_inventory": 28, "days_until_stockout": 4.7},
                    {"name": "Yoga Mat Premium", "current_inventory": 32, "days_until_stockout": 6.5}
                ],
                "threshold_days": 7,
                "total_at_risk": 3
            }
        
        else:
            return {
                "total_orders": 215,
                "total_revenue": 42850.75,
                "avg_order_value": 199.31,
                "unique_customers": 183,
                "time_period": "30 days",
                "conversion_rate": 4.2
            }
    
    def interpret_results(self, data: Dict[str, Any], question: str) -> str:
        """Convert raw data to business insights"""
        question_lower = question.lower()
        
        if "inventory" in question_lower or "reorder" in question_lower:
            daily_rate = data.get("avg_daily_sales", 0)
            current_inv = data.get("inventory_level", 0)
            product = data.get("product_title", "your product")
            
            # Calculate reorder quantity (7 days worth + 20% buffer)
            weekly_needed = daily_rate * 7 * 1.2
            reorder_qty = max(0, int(weekly_needed - current_inv))
            
            return f"Based on sales from the last {data.get('time_period', '30 days')}, " \
                   f"you sell an average of {daily_rate:.1f} units per day of '{product}'. " \
                   f"With {current_inv} units currently in stock, " \
                   f"we recommend ordering {reorder_qty} additional units to cover next week's demand with a 20% safety buffer."
        
        elif "top" in question_lower and "selling" in question_lower:
            products = data.get("top_products", [])
            product_list = "\n"
            for i, product in enumerate(products[:5], 1):
                product_list += f"{i}. {product['name']}: {product['sales']} units (${product['revenue']:.2f})\n"
            
            return f"Here are your top {len(products)} selling products from the last {data.get('time_period', 'week')}:{product_list}" \
                   f"Total revenue from these products: ${data.get('total_revenue', 0):.2f}"
        
        elif "out of stock" in question_lower or "stockout" in question_lower:
            at_risk = data.get("at_risk_products", [])
            if not at_risk:
                return f"Great news! No products are at immediate risk of going out of stock within the next {data.get('threshold_days', 7)} days."
            
            product_list = "\n"
            for product in at_risk:
                product_list += f"• {product['name']}: {product['current_inventory']} units left ({product['days_until_stockout']:.1f} days)\n"
            
            return f"We found {data.get('total_at_risk', 0)} products at risk of stockout within {data.get('threshold_days', 7)} days:{product_list}" \
                   f"Consider replenishing these products soon to avoid lost sales."
        
        else:
            return f"Here's your store performance for the last {data.get('time_period', '30 days')}:\n" \
                   f"• Total Orders: {data.get('total_orders', 0)}\n" \
                   f"• Total Revenue: ${data.get('total_revenue', 0):.2f}\n" \
                   f"• Average Order Value: ${data.get('avg_order_value', 0):.2f}\n" \
                   f"• Unique Customers: {data.get('unique_customers', 0)}\n" \
                   f"• Conversion Rate: {data.get('conversion_rate', 0)}%"
    
    def determine_confidence(self, question: str, data: Dict[str, Any]) -> str:
        """Determine confidence level in the response"""
        question_lower = question.lower()
        
        # High confidence for specific, answerable questions
        specific_keywords = ["inventory", "reorder", "top selling", "out of stock", "stockout"]
        if any(keyword in question_lower for keyword in specific_keywords):
            if data and len(data) > 0:
                return "high"
            else:
                return "medium"
        
        # Medium confidence for general questions
        general_keywords = ["how many", "what were", "which products"]
        if any(keyword in question_lower for keyword in general_keywords):
            return "medium"
        
        # Low confidence for ambiguous questions
        return "low"
    
    def process_question(self, store_id: str, question: str) -> Dict[str, Any]:
        """Main method to process user questions"""
        print(f"[Agent] Processing: {question}")
        
        # Step 1: Generate ShopifyQL
        shopifyql_query = self.generate_shopifyql(question)
        print(f"[Agent] Generated ShopifyQL query")
        
        # Step 2: Fetch data (mock implementation)
        data = self.fetch_mock_data(shopifyql_query)
        print(f"[Agent] Fetched {len(data)} data points")
        
        # Step 3: Interpret results
        answer = self.interpret_results(data, question)
        print(f"[Agent] Generated answer")
        
        # Step 4: Determine confidence
        confidence = self.determine_confidence(question, data)
        print(f"[Agent] Confidence level: {confidence}")
        
        return {
            "answer": answer,
            "confidence": confidence,
            "shopifyql_query": shopifyql_query.strip(),
            "data_points": data
        }