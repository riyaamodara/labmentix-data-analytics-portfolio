-- SQLite-compatible business analysis queries
-- Import ecommerce_orders.csv into a table named orders.

-- Overall KPIs
SELECT COUNT(DISTINCT Order_ID) AS total_orders,
 COUNT(DISTINCT Customer_ID) AS unique_customers,
 ROUND(SUM(Revenue),2) AS total_revenue,
 ROUND(SUM(Profit),2) AS total_profit,
 ROUND(100.0*SUM(Profit)/NULLIF(SUM(Revenue),0),2) AS profit_margin_pct
FROM orders;

-- Monthly revenue and profit
SELECT strftime('%Y-%m', Order_Date) AS month,
 ROUND(SUM(Revenue),2) AS revenue, ROUND(SUM(Profit),2) AS profit
FROM orders GROUP BY month ORDER BY month;

-- Category performance
SELECT Category, SUM(Units_Sold) AS units,
 ROUND(SUM(Revenue),2) AS revenue, ROUND(SUM(Profit),2) AS profit
FROM orders GROUP BY Category ORDER BY revenue DESC;

-- Regional and channel performance
SELECT Region, COUNT(DISTINCT Order_ID) AS orders, ROUND(SUM(Revenue),2) AS revenue
FROM orders GROUP BY Region ORDER BY revenue DESC;

SELECT Sales_Channel, ROUND(SUM(Revenue),2) AS revenue,
 ROUND(100.0*SUM(Revenue)/(SELECT SUM(Revenue) FROM orders),2) AS revenue_share_pct
FROM orders GROUP BY Sales_Channel ORDER BY revenue DESC;

-- Top products
SELECT Product, SUM(Units_Sold) AS units, ROUND(SUM(Revenue),2) AS revenue
FROM orders GROUP BY Product ORDER BY revenue DESC LIMIT 10;

-- Repeat customers
SELECT Customer_ID, COUNT(DISTINCT Order_ID) AS order_count,
 ROUND(SUM(Revenue),2) AS customer_revenue
FROM orders GROUP BY Customer_ID HAVING COUNT(DISTINCT Order_ID)>1
ORDER BY customer_revenue DESC;

-- Discount analysis (descriptive, not causal)
SELECT Discount_Rate, COUNT(*) AS orders,
 ROUND(AVG(Revenue),2) AS avg_revenue, ROUND(AVG(Profit),2) AS avg_profit
FROM orders GROUP BY Discount_Rate ORDER BY Discount_Rate;

-- Payment method mix
SELECT Payment_Method, COUNT(*) AS orders, ROUND(SUM(Revenue),2) AS revenue
FROM orders GROUP BY Payment_Method ORDER BY revenue DESC;
