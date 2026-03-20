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
"1273169:199:mf test1  Qualified = 3 DSP Natural Res Fund,ICICI Pharma Fund,Mirae Healthcare Fund",

"1254550:28:MF Equity Driven Fund Positions = 0",
"1254550:28:MF Equity Driven Fund Hold Equity  = 0",
"1254550:28:MF Equity Driven Fund Hold Debt = 0",
"1254550:28:MF Equity Driven Fund Hold Hybrid = 0",

"Start rebalance 1268533:216:MIP - MF",
"1254550:201:500 value debt fund End rebalance Time: 18610",

"Kafka consumer connected topic=momentum-trades partition=2",
"Momentum scanner started for NIFTY MID SELECT",
"Entry scanner executed successfully symbols processed=150",
"Exit scanner executed successfully symbols processed=120",

"Publishing trade signals to downstream system",
"Heartbeat OK for Momentum service"
]

warns = [

"""1254550:28:MF Equity Driven Fund Insufficient Amount 0 for HSBC Credit Risk Fund
	at com.definedge.momentum.MFMomentumKafkaService.rebalance(MFMomentumKafkaService.java:245)
	at com.definedge.momentum.MFMomentumKafkaService.process(MFMomentumKafkaService.java:188)
	at java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1144)""",

"""1268533:216:MIP - MF: Delete unprocessed basket 8 orders
	at com.definedge.momentum.MomentumDBService.cleanup(MomentumDBService.java:145)
	at com.definedge.momentum.MomentumDBService.process(MomentumDBService.java:102)
	at java.lang.Thread.run(Thread.java:829)""",

"""Kafka lag detected for topic=momentum-trades
Current lag=1800 messages
	at com.definedge.momentum.KafkaMonitor.checkLag(KafkaMonitor.java:44)
	at com.definedge.momentum.KafkaMonitor.run(KafkaMonitor.java:30)""",

"""Partial data received for momentum calculation:NIFTY
Missing indicators RSI/EMA
	at com.definedge.momentum.MomentumTradingScanner.scan(MomentumTradingScanner.java:319)
	at com.definedge.momentum.TradingKafkaService.entry(TradingKafkaService.java:186)""",

"""Slow rebalance detected:1268533:216:MIP - MF
Execution time=18610 ms
	at com.definedge.momentum.MFMomentumKafkaService.rebalance(MFMomentumKafkaService.java:245)
	at java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1144)"""

]

errors = [

# 1 JSON error
"""Failed to load trade momentum sample:1249574
com.fasterxml.jackson.core.JsonParseException: Unexpected character (',' (code 44))
	at com.fasterxml.jackson.core.JsonParser._constructReadException(JsonParser.java:2648)
	at com.fasterxml.jackson.core.json.ReaderBasedJsonParser._handleOddValue(ReaderBasedJsonParser.java:2055)
	at com.fasterxml.jackson.databind.ObjectMapper.readValue(ObjectMapper.java:3848)
	at com.definedge.momentum.MomentumDBService.load(MomentumDBService.java:124)
	at java.lang.Thread.run(Thread.java:829)""",

# 2 NullPointer
"""Failed:PAYTM: java.lang.NullPointerException
Cannot invoke "ChartConfigParam.getInt(String)" because "this.cf" is null
	at com.definedge.momentum.MomentumTradingScanner.<init>(MomentumTradingScanner.java:228)
	at com.definedge.momentum.TradingKafkaService.runExitScanner(TradingKafkaService.java:794)
	at com.definedge.momentum.TradingKafkaService.entry(TradingKafkaService.java:214)
	at java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1144)""",

# 3 ClassCast
"""Failed run scanner
java.lang.ClassCastException: ArrayList cannot be cast to IRenkoPoint
	at com.definedge.indicators.conditions.DSmartLineIndicatorCondition.isFreshBullishArrow(DSmartLineIndicatorCondition.java:765)
	at com.definedge.momentum.MomentumTradingScanner.scan(MomentumTradingScanner.java:319)
	at com.definedge.momentum.TradingKafkaService.entry(TradingKafkaService.java:186)
	at java.lang.Thread.run(Thread.java:829)""",

# 4 JSON simple error
"""Failed to process trade momentum VISH MULTICHART:1242549
Unexpected character (F) at position 0
	at org.json.simple.parser.Yylex.yylex(Yylex.java:610)
	at org.json.simple.parser.JSONParser.parse(JSONParser.java:118)
	at com.definedge.momentum.TradingKafkaService.entry(TradingKafkaService.java:145)
	at java.lang.Thread.run(Thread.java:829)""",

# 5 NullPointer deep
"""Failed:SBIN: java.lang.NullPointerException
Cannot invoke "Integer.intValue()" because "o" is null
	at com.definedge.charts.ChartConfigParam.getInt(ChartConfigParam.java:61)
	at com.definedge.momentum.MomentumTradingScanner.<init>(MomentumTradingScanner.java:228)
	at com.definedge.momentum.TradingKafkaService.runExitScanner(TradingKafkaService.java:794)
	at java.lang.Thread.run(Thread.java:829)""",

# 6 Kafka error
"""Kafka publish failed for trade signals
org.apache.kafka.common.errors.TimeoutException: Topic momentum-trades not available
	at org.apache.kafka.clients.NetworkClient.awaitMetadataUpdate(NetworkClient.java:912)
	at com.definedge.momentum.TradingKafkaService.publish(TradingKafkaService.java:310)
	at com.definedge.momentum.TradingKafkaService.entry(TradingKafkaService.java:214)
	at java.lang.Thread.run(Thread.java:829)""",

# 7 OutOfBounds
"""Momentum calculation failed:NIFTY MID SELECT
java.lang.IndexOutOfBoundsException: index=250 out of bounds for length=200
	at java.util.ArrayList.get(ArrayList.java:427)
	at com.definedge.momentum.MomentumTradingScanner.scan(MomentumTradingScanner.java:319)
	at com.definedge.momentum.TradingKafkaService.entry(TradingKafkaService.java:186)
	at java.lang.Thread.run(Thread.java:829)""",

# 8 OutOfMemory
"""Momentum scanner crashed
java.lang.OutOfMemoryError: Java heap space
	at java.util.Arrays.copyOf(Arrays.java:3332)
	at com.definedge.momentum.MomentumTradingScanner.scan(MomentumTradingScanner.java:319)
	at com.definedge.momentum.TradingKafkaService.entry(TradingKafkaService.java:186)
	at java.lang.Thread.run(Thread.java:829)""",

# 9 StackOverflow
"""Recursive strategy failure
java.lang.StackOverflowError
	at com.definedge.momentum.CustomStrategy.execute(CustomStrategy.java:45)
	at com.definedge.momentum.CustomStrategy.execute(CustomStrategy.java:46)
	at com.definedge.momentum.CustomStrategy.execute(CustomStrategy.java:47)
	at java.lang.Thread.run(Thread.java:829)""",

# 10 Generic multiple stocks
"""Failed multiple symbols
java.lang.NullPointerException
	at com.definedge.momentum.TradingKafkaService.entry(TradingKafkaService.java:214)
	at com.definedge.momentum.TradingKafkaService.lambda$receive$0(TradingKafkaService.java:84)
	at java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1144)
	at java.lang.Thread.run(Thread.java:829)"""

]

while True:

    r = random.randint(1,10)

    if r <= 5:
        logging.info(random.choice(infos))

    elif r <= 7:
        logging.warning(random.choice(warns))

    else:
        logging.error(random.choice(errors))

    time.sleep(5)