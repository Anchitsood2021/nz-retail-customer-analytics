"""Author a native PBIP using documented TMSL and schema-checked PBIR files."""
from __future__ import annotations

import json
from typing import Any
import uuid

import pandas as pd

from src.pbir_validation import validate_report_package
from src.utils import ROOT, write_json

BASE = "https://developer.microsoft.com/json-schemas/fabric/"
REPORT_SCHEMA = BASE + "item/report/definition/"
PBIR_DEFINITION_VERSION = "2.0.0"
TABLE_NAMES = {"dim_date": "DimDate", "dim_region": "DimRegion", "dim_store": "DimStore", "dim_customer": "DimCustomer",
               "dim_product": "DimProduct", "dim_channel": "DimChannel", "fact_sales": "FactSales",
               "rfm_customer": "RFMSnapshot", "security_user_region": "SecurityUserRegion"}
CURRENCY = '"NZ$"#,0.00;("NZ$"#,0.00);"NZ$"0.00'


def measures() -> list[dict[str, Any]]:
    """Each definition carries its plain-English explanation into the model."""
    definitions = [
        ("Net Sales", "SUM(FactSales[net_sales_cents]) / 100", CURRENCY, "Sales after discounts and event-date returns, excluding GST. Integer cents are divided only at presentation."),
        ("Gross Profit", "SUM(FactSales[profit_cents]) / 100", CURRENCY, "Net sales less recognised cost of goods. Returns reverse their original cost."),
        ("Cost of Goods", "SUM(FactSales[cost_cents]) / 100", CURRENCY, "Signed cost of goods in the selected event period."),
        ("GST", "SUM(FactSales[gst_cents]) / 100", CURRENCY, "GST calculated per line at 15%, rounded half away from zero."),
        ("Sales Including GST", "SUM(FactSales[sales_incl_gst_cents]) / 100", CURRENCY, "Net sales plus GST. Appropriate GST basis for card-spending comparisons, subject to coverage differences."),
        ("Gross Margin", "DIVIDE([Gross Profit], [Net Sales])", "0.00%", "Ratio of aggregate profit to aggregate sales; never an average of row margins."),
        ("Purchase Orders", 'COALESCE(CALCULATE(DISTINCTCOUNT(FactSales[order_id]), FactSales[event_type] = "Sale"), 0)', "#,0", "Distinct purchase orders. Multiple lines and later returns do not create extra orders."),
        ("Average Order Value", "DIVIDE([Net Sales], [Purchase Orders])", CURRENCY, "Event-period net revenue divided by purchase orders posted in that period. Returns can relate to older orders."),
        ("Active Customers", 'COALESCE(CALCULATE(DISTINCTCOUNT(FactSales[customer_key]), FactSales[event_type] = "Sale", FactSales[customer_key] > 0), 0)', "#,0", "Registered customers with a purchase in the current filter context; unidentified guests are excluded."),
        ("Repeat Customers", 'COUNTROWS(FILTER(VALUES(DimCustomer[customer_key]), DimCustomer[customer_key] > 0 && [Purchase Orders] >= 2))', "#,0", "Registered customers with at least two purchase orders in the selected context."),
        ("Repeat Purchase Rate", "DIVIDE([Repeat Customers], [Active Customers])", "0.00%", "Repeat customers divided by active registered customers for the same period and filters."),
        ("Sold Units", 'CALCULATE(SUM(FactSales[quantity]), FactSales[event_type] = "Sale")', "#,0", "Positive units sold on purchase lines."),
        ("Returned Units", '-CALCULATE(SUM(FactSales[quantity]), FactSales[event_type] = "Return")', "#,0", "Returns expressed as a positive count on the return event date."),
        ("Return Unit Rate", "DIVIDE([Returned Units], [Sold Units])", "0.00%", "Period returned units divided by period sold units; this is not a purchase-cohort return probability."),
        ("Net Sales PY", "CALCULATE([Net Sales], DATEADD(DimDate[date], -1, YEAR))", CURRENCY, "Shift the selected date set back one year. Blank when no comparable history exists."),
        ("YoY Growth", "DIVIDE([Net Sales] - [Net Sales PY], [Net Sales PY])", "0.00%", "Change from the same date selection one year earlier; a missing denominator remains blank."),
        ("Fiscal YTD Net Sales", "VAR Cutoff = MIN(MAX(DimDate[date]), DATE(2026,9,30))\nVAR FYStart = DATE(YEAR(Cutoff) - IF(MONTH(Cutoff)<4,1,0),4,1)\nRETURN CALCULATE([Net Sales], REMOVEFILTERS(DimDate), DATESBETWEEN(DimDate[date],FYStart,Cutoff))", CURRENCY, "Accumulate from 1 April to the selected cutoff, capped at the last observed data date."),
        ("Prior Fiscal YTD Net Sales", "VAR Cutoff = MIN(MAX(DimDate[date]), DATE(2026,9,30))\nVAR PriorCutoff = EDATE(Cutoff,-12)\nVAR FYStart = DATE(YEAR(PriorCutoff) - IF(MONTH(PriorCutoff)<4,1,0),4,1)\nRETURN CALCULATE([Net Sales], REMOVEFILTERS(DimDate), DATESBETWEEN(DimDate[date],FYStart,PriorCutoff))", CURRENCY, "Use the same elapsed financial-year dates one year earlier."),
        ("Fiscal YTD YoY Growth", "DIVIDE([Fiscal YTD Net Sales]-[Prior Fiscal YTD Net Sales],[Prior Fiscal YTD Net Sales])", "0.00%", "Compare financial YTD with matching prior-year dates, never a full prior year."),
        ("Segment Customers", "COUNTROWS(RFMSnapshot)", "#,0", "Registered customers in the fixed 30/09/2026 RFM snapshot, respecting region/customer security."),
        ("Snapshot Monetary Value", "SUM(RFMSnapshot[monetary_cents]) / 100", CURRENCY, "Net customer spending during the fixed 365-day RFM window. This measure does not respond to date, product or channel filters."),
    ]
    return [{"name": name, "expression": expression, "formatString": fmt, "description": description,
             "displayFolder": "Customer snapshot" if name in ["Segment Customers", "Snapshot Monetary Value"] else "Time intelligence" if "YTD" in name or name in ["Net Sales PY", "YoY Growth"] else "Commercial KPIs"}
            for name, expression, fmt, description in definitions]


def m_query(file_name: str, frame: pd.DataFrame) -> str:
    """Use explicit types and a parameterised local folder or SQL Server source."""
    conversions = []
    for column in frame:
        dtype = frame[column].dtype
        mtype = "type date" if pd.api.types.is_datetime64_any_dtype(dtype) else "Int64.Type" if pd.api.types.is_integer_dtype(dtype) else "type number" if pd.api.types.is_float_dtype(dtype) else "type text"
        conversions.append('{"' + column + '", ' + mtype + '}')
    return "\n".join([
        "let",
        f'    CsvSource = () => Csv.Document(File.Contents(DataFolder & "/{file_name}.csv"), [Delimiter=",", Columns={len(frame.columns)}, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        '    Source = if DataBackend = "SQLServer" then',
        f'        Sql.Database(SqlServer, SqlDatabase){{[Schema="dbo", Item="{file_name}"]}}[Data]',
        '        else Table.PromoteHeaders(CsvSource(), [PromoteAllScalars=true]),',
        '    Typed = Table.TransformColumnTypes(Source, {' + ', '.join(conversions) + '}, "en-NZ")',
        "in", "    Typed",
    ])


def build_model(dimensions: dict[str, pd.DataFrame], fact: pd.DataFrame, scored: pd.DataFrame, config: dict[str, Any]) -> dict[str, Any]:
    """Build a single-direction star with explicit regional security filters."""
    frames = {name: frame for name, frame in dimensions.items() if name in TABLE_NAMES}
    frames.update({"fact_sales": fact, "rfm_customer": scored})
    tables, query_export = [], []
    for source_name, frame in frames.items():
        name = TABLE_NAMES[source_name]
        columns = []
        for column in frame:
            dtype = frame[column].dtype
            data_type = "dateTime" if pd.api.types.is_datetime64_any_dtype(dtype) else "int64" if pd.api.types.is_integer_dtype(dtype) else "double" if pd.api.types.is_float_dtype(dtype) else "string"
            definition = {"name": column, "dataType": data_type, "sourceColumn": column, "summarizeBy": "none"}
            if data_type == "dateTime":
                definition["formatString"] = "dd/MM/yyyy"
            if column.endswith("_key") or column.endswith("_cents") or column in ["line_id", "original_line_id", "unit_price_cents", "discount_pct"]:
                definition["isHidden"] = True
            if name == "DimDate" and column == "date":
                definition["isKey"] = True
            columns.append(definition)
        query = m_query(source_name, frame)
        query_export.append(f"// Query: {name}\n{query}")
        table = {"name": name, "columns": columns, "partitions": [{"name": name, "mode": "import", "source": {"type": "m", "expression": query}}]}
        if name == "DimDate":
            table["dataCategory"] = "Time"
            table["hierarchies"] = [{"name": "Financial calendar", "levels": [{"name": "Financial year", "ordinal": 0, "column": "fiscal_year"}, {"name": "Month", "ordinal": 1, "column": "year_month"}, {"name": "Date", "ordinal": 2, "column": "date"}]}]
        if name == "SecurityUserRegion":
            table["isHidden"] = True
        tables.append(table)
    tables.append({"name": "_Measures", "columns": [{"name": "measure_anchor", "dataType": "int64", "sourceColumn": "measure_anchor", "isHidden": True}],
                   "partitions": [{"name": "_Measures", "mode": "import", "source": {"type": "m", "expression": "#table(type table[measure_anchor=Int64.Type], {{0}})"}}], "measures": measures()})
    tables.append({"name": "MetricSelector", "columns": [
        {"name": "Metric", "dataType": "string", "sourceColumn": "[Value1]", "type": "calculatedTableColumn", "sortByColumn": "Metric Order",
         "relatedColumnDetails": {"groupByColumns": [{"groupingColumn": "Metric Fields"}]}},
        {"name": "Metric Fields", "dataType": "string", "sourceColumn": "[Value2]", "type": "calculatedTableColumn", "isHidden": True,
         "extendedProperties": [{"name": "ParameterMetadata", "type": "json", "value": {"version": 3, "kind": 2}}]},
        {"name": "Metric Order", "dataType": "int64", "sourceColumn": "[Value3]", "type": "calculatedTableColumn", "isHidden": True}],
        "partitions": [{"name": "MetricSelector", "mode": "import", "source": {"type": "calculated", "expression": '{ ("Net sales", NAMEOF(\'_Measures\'[Net Sales]), 0), ("Gross profit", NAMEOF(\'_Measures\'[Gross Profit]), 1), ("Gross margin", NAMEOF(\'_Measures\'[Gross Margin]), 2) }'}}]})
    relationships = []
    for source, target, key in [("FactSales", "DimDate", "date_key"), ("FactSales", "DimRegion", "region_key"), ("FactSales", "DimStore", "store_key"), ("FactSales", "DimCustomer", "customer_key"), ("FactSales", "DimProduct", "product_key"), ("FactSales", "DimChannel", "channel_key"), ("RFMSnapshot", "DimCustomer", "customer_key"), ("RFMSnapshot", "DimRegion", "region_key")]:
        relationships.append({"name": str(uuid.uuid5(uuid.NAMESPACE_URL, f"nzretail/{source}/{target}")), "fromTable": source, "fromColumn": key,
                              "toTable": target, "toColumn": key, "fromCardinality": "many", "toCardinality": "one", "crossFilteringBehavior": "oneDirection"})
    allowed = 'SELECTCOLUMNS(FILTER(SecurityUserRegion, LOWER(SecurityUserRegion[user_upn]) = LOWER(USERPRINCIPALNAME())), "AllowedRegion", SecurityUserRegion[region_key])'
    permissions = [{"name": "DimRegion", "filterExpression": f"DimRegion[region_key] IN {allowed}"},
                   {"name": "DimStore", "filterExpression": f"DimStore[region_key] IN {allowed}"},
                   {"name": "DimCustomer", "filterExpression": f"DimCustomer[customer_key] = 0 || DimCustomer[region_key] IN {allowed}"},
                   {"name": "SecurityUserRegion", "filterExpression": "LOWER(SecurityUserRegion[user_upn]) = LOWER(USERPRINCIPALNAME())"}]
    expressions = []
    for name, value in {"DataFolder": (ROOT / "data/processed").as_posix(), "DataBackend": "CSV", "SqlServer": r".\SQLEXPRESS", "SqlDatabase": config["sqlserver_database"]}.items():
        expressions.append({"name": name, "kind": "m", "expression": '"' + value.replace('"', '""') + '" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'})
    model = {"name": "NZRetail", "compatibilityLevel": 1601, "model": {"culture": "en-NZ", "defaultPowerBIDataSourceVersion": "powerBI_V3",
             "discourageImplicitMeasures": True, "tables": tables, "relationships": relationships, "expressions": expressions,
             "roles": [{"name": "RegionalManager", "modelPermission": "read", "tablePermissions": permissions}],
             "annotations": [{"name": "__PBI_TimeIntelligenceEnabled", "value": "0"}]}}
    (ROOT / "powerbi/power_query.m").write_text("\n\n".join(query_export) + "\n", encoding="utf-8")
    (ROOT / "powerbi/measures.dax").write_text("\n\n".join(f"// {m['description']}\n{m['name']} =\n{m['expression']}" for m in measures()) + "\n", encoding="utf-8")
    write_json(ROOT / "powerbi/measures_metadata.json", measures())
    return model


def literal(value: Any) -> dict[str, Any]:
    """Encode Power BI formatting literals using the public expression schema."""
    if isinstance(value, str):
        encoded = "'" + value.replace("'", "''") + "'"
    elif isinstance(value, bool):
        encoded = str(value).lower()
    else:
        encoded = f"{value}D"
    return {"expr": {"Literal": {"Value": encoded}}}


def field(table: str, column: str, is_measure: bool = False) -> dict[str, Any]:
    """Reference a model field without relying on visual display names."""
    return {"Measure" if is_measure else "Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": column}}


def projection(table: str, column: str, measure: bool = False) -> dict[str, Any]:
    """Create a semantic-query projection for one visual field well."""
    return {"field": field(table, column, measure), "queryRef": f"{table}.{column}", "nativeQueryRef": column}


def visual(name: str, visual_type: str, title: str, x: int, y: int, width: int, height: int,
           order: int, roles: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    """Give each visual a unique name, readable title, alt text and tab order."""
    return {"$schema": REPORT_SCHEMA + "visualContainer/2.4.0/schema.json", "name": name,
            "position": {"x": x, "y": y, "z": order, "width": width, "height": height, "tabOrder": order},
            "visual": {"visualType": visual_type, "query": {"queryState": {role: {"projections": values} for role, values in roles.items()}},
                       "visualContainerObjects": {"title": [{"properties": {"show": literal(True), "text": literal(title), "fontSize": literal(12)}}],
                                                  "general": [{"properties": {"altText": literal(title + ". Synthetic NZ retailer; keyboard-accessible data is available through Show as a table.")}}]}}}


def build_report() -> None:
    """Create executive, operational, customer, drill-through and tooltip pages."""
    directory = ROOT / "powerbi/NZRetail.Report/definition"
    write_json(directory / "version.json", {"$schema": REPORT_SCHEMA + "versionMetadata/1.0.0/schema.json", "version": PBIR_DEFINITION_VERSION})
    theme = {"name": "Harbour Retail", "dataColors": ["#183153", "#007F86", "#C06A20", "#6D5A8E", "#678064", "#A44248"],
             "background": "#FFFFFF", "foreground": "#183153", "tableAccent": "#007F86",
             "textClasses": {"title": {"fontFace": "Segoe UI", "fontSize": 14}, "label": {"fontFace": "Segoe UI", "fontSize": 11}}}
    write_json(ROOT / "powerbi/theme.json", theme)
    write_json(ROOT / "powerbi/NZRetail.Report/StaticResources/RegisteredResources/HarbourRetail.json", theme)
    write_json(directory / "report.json", {"$schema": REPORT_SCHEMA + "report/1.0.0/schema.json", "layoutOptimization": "None",
        "themeCollection": {"customTheme": {"name": "HarbourRetail", "reportVersionAtImport": "4.0", "type": "RegisteredResources"}},
        "resourcePackages": [{"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": "HarbourRetail", "path": "HarbourRetail.json", "type": "CustomTheme"}]}]})
    pages = [("Executive", "Executive performance"), ("Regions", "Regional operations"), ("Customers", "Customers: snapshot 30/09/2026"), ("RegionDetail", "Region detail"), ("MarginTooltip", "Margin detail")]
    write_json(directory / "pages/pages.json", {"$schema": REPORT_SCHEMA + "pagesMetadata/1.0.0/schema.json", "pageOrder": [p[0] for p in pages], "activePageName": "Executive"})
    wireframes = []
    for page_name, display_name in pages:
        page = {"$schema": REPORT_SCHEMA + "page/2.0.0/schema.json", "name": page_name, "displayName": display_name, "displayOption": "FitToPage", "width": 1280, "height": 720}
        visuals = []
        if page_name in ["Executive", "Regions", "RegionDetail"]:
            cards = ["Net Sales", "Gross Profit", "Gross Margin", "Purchase Orders"]
            for i, measure in enumerate(cards):
                visuals.append(visual(f"{page_name}_KPI{i}", "card", measure + (" (NZD excl GST)" if i < 2 else ""), 20 + i * 250, 12, 240, 115, i,
                                      {"Values": [projection("_Measures", measure, True)]}))
            visuals.append(visual(page_name + "_RegionSlicer", "slicer", "Sales region", 1030, 12, 230, 115, 4, {"Values": [projection("DimRegion", "region_name")]}))
            visuals.append(visual(page_name + "_DateSlicer", "slicer", "Date selection (dd/mm/yyyy)", 20, 135, 400, 80, 5, {"Values": [projection("DimDate", "date")]}))
            visuals.append(visual(page_name + "_ChannelSlicer", "slicer", "Channel", 440, 135, 260, 80, 6, {"Values": [projection("DimChannel", "channel_name")]}))
            if page_name == "Executive":
                visuals.append(visual("Executive_Trend", "lineChart", "Monthly sales and gross profit", 20, 230, 790, 305, 7,
                                      {"Category": [projection("DimDate", "year_month")], "Y": [projection("_Measures", "Net Sales", True), projection("_Measures", "Gross Profit", True)]}))
                visuals.append(visual("Executive_Category", "clusteredBarChart", "Gross margin by category", 830, 230, 430, 305, 8,
                                      {"Category": [projection("DimProduct", "category")], "Y": [projection("_Measures", "Gross Margin", True)]}))
                visuals.append(visual("Executive_YTD", "card", "Matching fiscal YTD growth", 20, 550, 300, 140, 9, {"Values": [projection("_Measures", "Fiscal YTD YoY Growth", True)]}))
                visuals.append(visual("Executive_Returns", "card", "Return unit rate (event period)", 340, 550, 300, 140, 10, {"Values": [projection("_Measures", "Return Unit Rate", True)]}))
                visuals.append(visual("Executive_Repeat", "card", "Repeat purchasing: registered customers", 660, 550, 600, 140, 11, {"Values": [projection("_Measures", "Repeat Purchase Rate", True)]}))
            else:
                category = "region_name" if page_name == "Regions" else "store_name"
                table = "DimRegion" if page_name == "Regions" else "DimStore"
                chart = visual(page_name + "_Comparison", "clusteredBarChart", "Select a metric; right-click a region to drill through", 20, 230, 760, 450, 7,
                               {"Category": [projection(table, category)], "Y": [projection("_Measures", "Net Sales", True)]})
                chart["visual"]["query"]["queryState"]["Y"]["fieldParameters"] = [{"parameterExpr": field("MetricSelector", "Metric Fields"), "index": 0, "length": 1}]
                chart["visual"]["visualContainerObjects"]["visualTooltip"] = [{"properties": {"show": literal(True), "type": literal("ReportPage"), "section": literal("MarginTooltip")}}]
                visuals.append(chart)
                visuals.append(visual(page_name + "_Metric", "slicer", "Metric field parameter", 800, 230, 460, 150, 8, {"Values": [projection("MetricSelector", "Metric")]}))
                visuals.append(visual(page_name + "_Table", "tableEx", "Operational measures", 800, 400, 460, 280, 9,
                                      {"Values": [projection(table, category), projection("_Measures", "Average Order Value", True), projection("_Measures", "Return Unit Rate", True)]}))
        elif page_name == "Customers":
            visuals.append(visual("Customers_Region", "slicer", "Sales region", 20, 20, 400, 100, 0, {"Values": [projection("DimRegion", "region_name")]}))
            visuals.append(visual("Customers_Count", "card", "Registered customer snapshot", 440, 20, 400, 100, 1, {"Values": [projection("_Measures", "Segment Customers", True)]}))
            visuals.append(visual("Customers_Segments", "clusteredBarChart", "RFM segments: fixed 365-day window to 30/09/2026", 20, 150, 700, 530, 2,
                                  {"Category": [projection("RFMSnapshot", "segment")], "Y": [projection("_Measures", "Segment Customers", True)]}))
            visuals.append(visual("Customers_Table", "tableEx", "Net monetary value by segment (NZD)", 750, 150, 510, 530, 3,
                                  {"Values": [projection("RFMSnapshot", "segment"), projection("_Measures", "Segment Customers", True), projection("_Measures", "Snapshot Monetary Value", True)]}))
        else:
            page.update({"width": 400, "height": 260, "type": "Tooltip", "visibility": "HiddenInViewMode", "pageBinding": {"name": "MarginBinding", "type": "Tooltip"}})
            visuals.append(visual("Tooltip_Margin", "card", "Gross margin", 10, 10, 380, 115, 0, {"Values": [projection("_Measures", "Gross Margin", True)]}))
            visuals.append(visual("Tooltip_Returns", "card", "Return unit rate", 10, 135, 380, 115, 1, {"Values": [projection("_Measures", "Return Unit Rate", True)]}))
        if page_name == "RegionDetail":
            page.update({"type": "Drillthrough", "visibility": "HiddenInViewMode", "pageBinding": {"name": "RegionBinding", "type": "Drillthrough", "parameters": [{"name": "Region", "fieldExpr": field("DimRegion", "region_name")}], "acceptsFilterContext": "Default"}})
        write_json(directory / "pages" / page_name / "page.json", page)
        for item in visuals:
            write_json(directory / "pages" / page_name / "visuals" / item["name"] / "visual.json", item)
            wireframes.append({"page": display_name, "visual": item["name"], "type": item["visual"]["visualType"], "title": item["visual"]["visualContainerObjects"]["title"][0]["properties"]["text"]["expr"]["Literal"]["Value"], "position": item["position"], "query": item["visual"]["query"]})
    write_json(ROOT / "powerbi/wireframes.json", wireframes)
    write_json(directory / "bookmarks/bookmarks.json", {"$schema": REPORT_SCHEMA + "bookmarksMetadata/1.0.0/schema.json", "items": [{"name": "ExecutiveOverview"}, {"name": "CustomerOverview"}]})
    for name, title, page in [("ExecutiveOverview", "Executive overview", "Executive"), ("CustomerOverview", "Customer snapshot", "Customers")]:
        write_json(directory / "bookmarks" / (name + ".bookmark.json"), {"$schema": REPORT_SCHEMA + "bookmark/1.0.0/schema.json", "name": name, "displayName": title,
            "options": {"suppressData": True, "suppressDisplay": True}, "explorationState": {"version": "1.3", "activeSection": page, "sections": {page: {"visualContainers": {}}}}})


def build_powerbi(dimensions: dict[str, pd.DataFrame], fact: pd.DataFrame, scored: pd.DataFrame,
                  config: dict[str, Any], rebuild: bool = False) -> None:
    """Preserve user report edits by default; only refresh the local data-folder parameter."""
    path = ROOT / "powerbi/NZRetail.SemanticModel/model.bim"
    if path.exists() and not rebuild:
        validate_report_package(ROOT / "powerbi/NZRetail.Report")
        model = json.loads(path.read_text(encoding="utf-8"))
        expression = next(e for e in model["model"]["expressions"] if e["name"] == "DataFolder")
        expression["expression"] = '"' + (ROOT / "data/processed").as_posix() + '" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'
        write_json(path, model)
        return
    (ROOT / "powerbi").mkdir(exist_ok=True)
    write_json(path, build_model(dimensions, fact, scored, config))
    write_json(path.parent / "definition.pbism", {"$schema": BASE + "item/semanticModel/definitionProperties/1.0.0/schema.json", "version": "4.0", "settings": {}})
    write_json(ROOT / "powerbi/NZRetail.Report/definition.pbir", {"$schema": BASE + "item/report/definitionProperties/2.0.0/schema.json", "version": "4.0", "datasetReference": {"byPath": {"path": "../NZRetail.SemanticModel"}}})
    write_json(ROOT / "powerbi/NZRetail.pbip", {"$schema": BASE + "pbip/pbipProperties/1.0.0/schema.json", "version": "1.0", "artifacts": [{"report": {"path": "NZRetail.Report"}}], "settings": {"enableAutoRecovery": True}})
    build_report()
    validate_report_package(ROOT / "powerbi/NZRetail.Report")
