import logging
import random
import time

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [com.def.mom.TradingKafkaService] (pool-9-thread-%(process)d) MOMENTUM - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

infos = [

"1257973:10624:1. Midcap150 MT 50 Outgoing: 0",
"1257973:10624:1. Midcap150 MT 50 End Exit with 0 Time: 5",
"1257973:10624:1. Midcap150 MT 50 Qualified = 2 NATIONALUM,INDUSTOWER",
"1257973:10624:1. Midcap150 MT 50 Hold  = 7 UNOMINDA,APLAPOLLO,COFORGE,NATIONALUM,LUPIN,FEDERALBNK,INDUSTOWER",

"1273169:199:mf test1  Scanning time:4870",
"1273169:199:mf test1  Qualified = 3 DSP Natural Res & New Energy Fund(G)-Direct Plan,ICICI Pru Nifty Pharma Index Fund(G)-Direct Plan,Mirae Asset Healthcare Fund(G)-Direct Plan",

"1254550:28:MF Equity Driven Fund Positions = 0",
"1254550:28:MF Equity Driven Fund Hold Equity  = 0",
"1254550:28:MF Equity Driven Fund Hold Debt = 0",
"1254550:28:MF Equity Driven Fund Hold Hybrid = 0",

"Start rebalance 1268533:216:MIP - MF",
"1254550:201:500 value debt fund End rebalance Time: 18610"
]

warns = [

"1254550:28:MF Equity Driven Fund Insufficient Amount 0 for HSBC Credit Risk Fund(G)-Direct Plan",
"1254550:28:MF Equity Driven Fund Insufficient Amount 0 for Nippon India Medium Duration Fund(G)-Direct Plan",
"1254550:28:MF Equity Driven Fund Insufficient Amount 0 for Quant Multi Asset Allocation Fund(G)-Direct Plan",
"1268533:216:MIP - MF: Delete unprocessed basket 8 orders"
]

errors = [

"""Failed to load trade momentum sample:1249574: com.fasterxml.jackson.core.JsonParseException: Unexpected character (',' (code 44)): expected a valid value""",

"""Failed:PAYTM: java.lang.NullPointerException: Cannot invoke "com.definedge.charts.ChartConfigParam.getInt(String)" because "this.cf" is null""",

"""Failed run scanner:: java.lang.ClassCastException: class java.util.ArrayList cannot be cast to class com.definedge.charts.IRenkoPoint""",

"""Failed to process trade momentum VISH MULTICHART:1242549: Unexpected character (F) at position 0.""",

"""Failed:SBIN: java.lang.NullPointerException: Cannot invoke "java.lang.Integer.intValue()" because "o" is null""",

"""Failed:UNOMINDA: java.lang.NullPointerException""",
"""Failed:APLAPOLLO: java.lang.NullPointerException""",
"""Failed:COFORGE: java.lang.NullPointerException""",
"""Failed:NATIONALUM: java.lang.NullPointerException""",
"""Failed:LUPIN: java.lang.NullPointerException""",
"""Failed:FEDERALBNK: java.lang.NullPointerException""",
"""Failed:INDUSTOWER: java.lang.NullPointerException""",
"""Failed:MOTHERSON: java.lang.NullPointerException""",
"""Failed:MCX: java.lang.NullPointerException""",
"""Failed:PNB: java.lang.NullPointerException""",
"""Failed:CANBK: java.lang.NullPointerException"""
]

while True:

    r = random.randint(1,10)

    if r <= 5:
        logging.info(random.choice(infos))

    elif r <= 7:
        logging.warning(random.choice(warns))

    else:
        logging.error(random.choice(errors))

    time.sleep(2)