SELECT CustomerID, COUNT(DISTINCT InvoiceNo) AS Orders,
       ROUND(SUM(Amount), 2) AS GrossGBP, MAX(InvoiceDate) AS LastPurchase
FROM sales
GROUP BY CustomerID
ORDER BY Orders DESC, CustomerID;
