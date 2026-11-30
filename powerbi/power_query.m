// Query: DimRegion
let
    CsvSource = () => Csv.Document(File.Contents(DataFolder & "/dim_region.csv"), [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Source = if DataBackend = "SQLServer" then
        Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="dim_region"]}[Data]
        else Table.PromoteHeaders(CsvSource(), [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Source, {{"region_key", Int64.Type}, {"region_name", type text}, {"benchmark_share", type number}, {"holiday_subdivision", type text}}, "en-NZ")
in
    Typed

// Query: DimStore
let
    CsvSource = () => Csv.Document(File.Contents(DataFolder & "/dim_store.csv"), [Delimiter=",", Columns=5, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Source = if DataBackend = "SQLServer" then
        Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="dim_store"]}[Data]
        else Table.PromoteHeaders(CsvSource(), [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Source, {{"store_key", Int64.Type}, {"region_key", Int64.Type}, {"store_name", type text}, {"town", type text}, {"holiday_subdivision", type text}}, "en-NZ")
in
    Typed

// Query: DimCustomer
let
    CsvSource = () => Csv.Document(File.Contents(DataFolder & "/dim_customer.csv"), [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Source = if DataBackend = "SQLServer" then
        Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="dim_customer"]}[Data]
        else Table.PromoteHeaders(CsvSource(), [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Source, {{"customer_key", Int64.Type}, {"region_key", Int64.Type}, {"customer_label", type text}, {"is_registered", Int64.Type}}, "en-NZ")
in
    Typed

// Query: DimProduct
let
    CsvSource = () => Csv.Document(File.Contents(DataFolder & "/dim_product.csv"), [Delimiter=",", Columns=5, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Source = if DataBackend = "SQLServer" then
        Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="dim_product"]}[Data]
        else Table.PromoteHeaders(CsvSource(), [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Source, {{"product_key", Int64.Type}, {"category", type text}, {"list_price_cents", Int64.Type}, {"standard_cost_cents", Int64.Type}, {"product_name", type text}}, "en-NZ")
in
    Typed

// Query: DimChannel
let
    CsvSource = () => Csv.Document(File.Contents(DataFolder & "/dim_channel.csv"), [Delimiter=",", Columns=2, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Source = if DataBackend = "SQLServer" then
        Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="dim_channel"]}[Data]
        else Table.PromoteHeaders(CsvSource(), [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Source, {{"channel_key", Int64.Type}, {"channel_name", type text}}, "en-NZ")
in
    Typed

// Query: DimDate
let
    CsvSource = () => Csv.Document(File.Contents(DataFolder & "/dim_date.csv"), [Delimiter=",", Columns=13, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Source = if DataBackend = "SQLServer" then
        Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="dim_date"]}[Data]
        else Table.PromoteHeaders(CsvSource(), [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Source, {{"date", type date}, {"date_key", Int64.Type}, {"year", Int64.Type}, {"month_number", Int64.Type}, {"month_start", type date}, {"year_month", type text}, {"fiscal_year", Int64.Type}, {"fiscal_month", Int64.Type}, {"weekday_number", Int64.Type}, {"is_weekend", Int64.Type}, {"national_holiday", type text}, {"is_national_holiday", Int64.Type}, {"is_observed_data", Int64.Type}}, "en-NZ")
in
    Typed

// Query: SecurityUserRegion
let
    CsvSource = () => Csv.Document(File.Contents(DataFolder & "/security_user_region.csv"), [Delimiter=",", Columns=2, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Source = if DataBackend = "SQLServer" then
        Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="security_user_region"]}[Data]
        else Table.PromoteHeaders(CsvSource(), [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Source, {{"user_upn", type text}, {"region_key", Int64.Type}}, "en-NZ")
in
    Typed

// Query: FactSales
let
    CsvSource = () => Csv.Document(File.Contents(DataFolder & "/fact_sales.csv"), [Delimiter=",", Columns=22, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Source = if DataBackend = "SQLServer" then
        Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="fact_sales"]}[Data]
        else Table.PromoteHeaders(CsvSource(), [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Source, {{"line_id", Int64.Type}, {"original_line_id", Int64.Type}, {"order_id", Int64.Type}, {"event_date", type date}, {"event_type", type text}, {"region_key", Int64.Type}, {"store_key", Int64.Type}, {"customer_key", Int64.Type}, {"product_key", Int64.Type}, {"channel_key", Int64.Type}, {"quantity", Int64.Type}, {"unit_price_cents", Int64.Type}, {"unit_cost_cents", Int64.Type}, {"discount_pct", Int64.Type}, {"date_key", Int64.Type}, {"gross_sales_cents", Int64.Type}, {"discount_cents", Int64.Type}, {"net_sales_cents", Int64.Type}, {"gst_cents", Int64.Type}, {"sales_incl_gst_cents", Int64.Type}, {"cost_cents", Int64.Type}, {"profit_cents", Int64.Type}}, "en-NZ")
in
    Typed

// Query: RFMSnapshot
let
    CsvSource = () => Csv.Document(File.Contents(DataFolder & "/rfm_customer.csv"), [Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Source = if DataBackend = "SQLServer" then
        Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="rfm_customer"]}[Data]
        else Table.PromoteHeaders(CsvSource(), [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Source, {{"customer_key", Int64.Type}, {"region_key", Int64.Type}, {"as_of_date", type date}, {"recency_days", Int64.Type}, {"frequency_orders", Int64.Type}, {"monetary_cents", Int64.Type}, {"r_score", Int64.Type}, {"f_score", Int64.Type}, {"m_score", Int64.Type}, {"segment", type text}}, "en-NZ")
in
    Typed
