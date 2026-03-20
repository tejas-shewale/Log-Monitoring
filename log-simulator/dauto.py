import logging
import random
import time

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [com.def.buz.AbstractStrategyProcessor] (M-NFO-%(process)d) DAUTO - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

infos = [

"Entry1:1859 PF:IEX-I 1M: 120226 15:28:00 :O:126.14:H:126.14:L:126.14:C:126.14",
"Exit1:7682 OHLC:PFIZER 1M: 120226 15:28:00 :O:5125.00:H:5127.30:L:5101.00:C:5101.00",

"Processed Candle:NSE:Tue Jan 13 09:19:00 IST 2026:733",
"Processed Candle:NFO:Tue Jan 13 09:20:00 IST 2026:734",

"Strategy evaluation started :1859:NIFTY CE",
"Strategy evaluation completed :1859:NIFTY CE result=NO_SIGNAL",

"Indicator calculation completed :EMA:NIFTY: value=18650.25",
"Indicator calculation completed :RSI:NIFTY: value=62.34",

"TPACK:NSE:125000",
"TPACK:NFO:98000",

"Health check OK",
"Heartbeat received from market feed",

"Tick received:NSE:NIFTY price=18655.20 volume=1200",
"Tick received:NFO:NIFTY CE price=120.50 volume=450",

"Order evaluation completed :BUY:NIFTY CE: decision=REJECTED",
"Order evaluation completed :SELL:INFY: decision=PLACED",

"Kafka message consumed successfully topic=market-data partition=2 offset=88321",

"Cache updated for symbol=NIFTY",
"Watchlist refresh completed for strategyId=1859"

]

warns = [

"""Criteria:8183:WIPRO:2026-02-24:CE:LEVEL:1:219.14
No strike price found in specified range
	at com.definedge.strategy.OptionStrategy.findStrike(OptionStrategy.java:112)
	at com.definedge.buzzer.AlgoStrategyProcessor.evaluateStrategy(AlgoStrategyProcessor.java:246)""",

"""Slow strategy execution detected :1859:NIFTY CE
Execution time=5021 ms
	at com.definedge.buzzer.AlgoStrategyProcessor.evaluateStrategy(AlgoStrategyProcessor.java:246)
	at com.definedge.listener.TickListenerAdapter.dispatchMinute(TickListenerAdapter.java:464)""",

"""Market data delay detected:NSE
Delay=2500 ms
	at com.definedge.market.MarketDataService.validateLatency(MarketDataService.java:78)
	at com.definedge.listener.TickListenerAdapter.dispatchMinute(TickListenerAdapter.java:464)""",

"""Retrying failed order placement :BUY:NIFTY CE
Attempt=2
	at com.definedge.order.OrderService.placeOrder(OrderService.java:101)
	at com.definedge.strategy.TradeExecutor.execute(TradeExecutor.java:56)""",

"""Kafka consumer lag detected topic=market-data
Current lag=1500 messages
	at com.definedge.kafka.ConsumerMonitor.checkLag(ConsumerMonitor.java:44)
	at com.definedge.kafka.ConsumerMonitor.run(ConsumerMonitor.java:30)""",

"""Partial data received for candle:NIFTY
Missing OHLC values
	at com.definedge.indicators.CandleBuilder.build(CandleBuilder.java:67)
	at com.definedge.buzzer.AbstractStrategyProcessor.processCandle(AbstractStrategyProcessor.java:1901)""",

"""Strategy skipped due to insufficient data :1859:NIFTY CE
Required candles=50, available=32
	at com.definedge.strategy.BaseStrategy.validate(BaseStrategy.java:45)
	at com.definedge.buzzer.AlgoStrategyProcessor.evaluateStrategy(AlgoStrategyProcessor.java:246)""",

"""Connection pool usage high
Active connections=48, Max=50
	at com.mchange.v2.c3p0.impl.AbstractPoolBackedDataSource.getConnection(AbstractPoolBackedDataSource.java:140)""",

"""Duplicate tick ignored:NSE:NIFTY price=18655.20
	at com.definedge.listener.TickListenerAdapter.filterDuplicate(TickListenerAdapter.java:312)
	at com.definedge.listener.TickListenerAdapter.dispatchMinute(TickListenerAdapter.java:464)"""

]

errors = [

# 1
"""EOD Filter check failed :4756:D SMART SELL:KPITTECH-I:null
	at com.definedge.buzzer.filters.EODFilter.check(EODFilter.java:112)
	at com.definedge.buzzer.AlgoStrategyProcessor.evaluateStrategy(AlgoStrategyProcessor.java:246)
	at com.definedge.buzzer.AbstractStrategyProcessor.processCandle(AbstractStrategyProcessor.java:1901)
	at com.definedge.listener.TickListenerAdapter.dispatchMinute(TickListenerAdapter.java:464)
	at java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1144)""",

# 2
"""Condition evaluation failed :1108:Stradle point and figure:TICK:PANDF:NIFTY 24-Feb-2026 CE 25900
java.lang.ArrayIndexOutOfBoundsException: Index 10 out of bounds for length 10
	at com.definedge.indicators.PFIndicator.getValue(PFIndicator.java:87)
	at com.definedge.buzzer.SBIndicatorConditionEvaluator.justProcess(SBIndicatorConditionEvaluator.java:113)
	at com.definedge.buzzer.SBEvaluator.justProcessIndicators(SBEvaluator.java:67)
	at com.definedge.buzzer.AlgoStrategyProcessor.evaluateStrategy(AlgoStrategyProcessor.java:246)""",

# 3
"""Condition evaluation failed :3040:Options Buy CE:ONE_MIN:CANDLE:NIFTY 13-Jan-2026 CE 25600
java.lang.IndexOutOfBoundsException: Index 250 out of bounds for length 250
	at java.util.ArrayList.get(ArrayList.java:427)
	at com.definedge.indicators.CandleIndicator.calculate(CandleIndicator.java:54)
	at com.definedge.buzzer.SBIndicatorConditionEvaluator.justProcess(SBIndicatorConditionEvaluator.java:113)
	at com.definedge.buzzer.AlgoStrategyProcessor.evaluateStrategy(AlgoStrategyProcessor.java:246)""",

# 4
"""Condition evaluation failed :2442:stock_equity:ONE_MIN:RENKO:AIIL
java.lang.IndexOutOfBoundsException: index=3598, currIdx=5713, capacity=1000
	at com.definedge.buzzer.CircularBufferList.get(CircularBufferList.java:43)
	at com.definedge.indicators.RenkoIndicator.calculate(RenkoIndicator.java:92)
	at com.definedge.buzzer.SBEvaluator.justProcessIndicators(SBEvaluator.java:67)
	at com.definedge.buzzer.AbstractStrategyProcessor.processCandle(AbstractStrategyProcessor.java:1901)""",

# 5
"""Condition evaluation failed :2128:Mid Buy PE:ONE_MIN:RENKO:NIFTY MID SELECT
java.lang.ClassCastException: class com.definedge.buzzer.CircularBufferList cannot be cast to class com.definedge.charts.IRenkoPoint
	at com.definedge.indicators.RenkoIndicator.getPoints(RenkoIndicator.java:66)
	at com.definedge.buzzer.SBIndicatorConditionEvaluator.justProcess(SBIndicatorConditionEvaluator.java:113)
	at com.definedge.buzzer.AlgoStrategyProcessor.evaluateStrategy(AlgoStrategyProcessor.java:246)
	at java.lang.Thread.run(Thread.java:829)""",

# 6
"""Condition evaluation failed :4779:P&F Short POS:DAILY:PANDF:INFY-I
java.lang.IndexOutOfBoundsException: index=332, currIdx=590, capacity=250
	at com.definedge.buzzer.CircularBufferList.get(CircularBufferList.java:43)
	at com.definedge.indicators.DSmartLineIndicatorPFCalculator.getPointValuesAt(DSmartLineIndicatorPFCalculator.java:74)
	at com.definedge.buzzer.SBIndicatorConditionEvaluator.justProcess(SBIndicatorConditionEvaluator.java:113)
	at com.definedge.buzzer.AlgoStrategyProcessor.evaluateStrategy(AlgoStrategyProcessor.java:246)""",

# 7
"""Strategy execution failed :8891:Breakout Strategy:NSE
java.lang.NullPointerException: Cannot invoke "java.util.List.size()" because "candles" is null
	at com.definedge.strategy.BreakoutStrategy.process(BreakoutStrategy.java:145)
	at com.definedge.buzzer.AlgoStrategyProcessor.evaluateStrategy(AlgoStrategyProcessor.java:246)
	at com.definedge.listener.TickListenerAdapter.dispatchMinute(TickListenerAdapter.java:464)
	at java.lang.Thread.run(Thread.java:829)""",

# 8
"""Indicator calculation failed :6672:EMA Strategy:NSE
java.lang.ArithmeticException: / by zero
	at com.definedge.indicators.EMAIndicator.calculate(EMAIndicator.java:77)
	at com.definedge.buzzer.SBEvaluator.justProcessIndicators(SBEvaluator.java:67)
	at com.definedge.buzzer.AbstractStrategyProcessor.processCandle(AbstractStrategyProcessor.java:1901)
	at java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1144)""",

# 9
"""Order placement failed :3321:BUY:NIFTY CE
java.lang.IllegalStateException: Order service unavailable
	at com.definedge.order.OrderService.placeOrder(OrderService.java:101)
	at com.definedge.strategy.TradeExecutor.execute(TradeExecutor.java:56)
	at com.definedge.buzzer.AlgoStrategyProcessor.evaluateStrategy(AlgoStrategyProcessor.java:246)
	at java.lang.Thread.run(Thread.java:829)""",

# 10
"""Data fetch failed :7782:MarketDataService:NSE
java.net.SocketTimeoutException: Read timed out
	at java.net.SocketInputStream.socketRead0(Native Method)
	at java.net.SocketInputStream.read(SocketInputStream.java:159)
	at com.definedge.market.MarketDataService.fetch(MarketDataService.java:88)
	at com.definedge.listener.TickListenerAdapter.dispatchMinute(TickListenerAdapter.java:464)""",

# 11
"""Kafka processing failed :9912:TickConsumer
org.apache.kafka.common.errors.TimeoutException: Failed to update metadata
	at org.apache.kafka.clients.NetworkClient.awaitMetadataUpdate(NetworkClient.java:912)
	at org.apache.kafka.clients.consumer.KafkaConsumer.poll(KafkaConsumer.java:1225)
	at com.definedge.kafka.TickConsumer.consume(TickConsumer.java:45)
	at java.lang.Thread.run(Thread.java:829)""",

# 12
"""Trade validation failed :5566:SELL:INFY
java.lang.IllegalArgumentException: Quantity cannot be negative
	at com.definedge.trade.ValidationService.validate(ValidationService.java:33)
	at com.definedge.strategy.TradeExecutor.execute(TradeExecutor.java:56)
	at com.definedge.buzzer.AlgoStrategyProcessor.evaluateStrategy(AlgoStrategyProcessor.java:246)
	at java.lang.Thread.run(Thread.java:829)""",

# 13
"""Renko build failed :8821:NIFTY MID SELECT
java.lang.OutOfMemoryError: Java heap space
	at java.util.Arrays.copyOf(Arrays.java:3332)
	at com.definedge.indicators.RenkoIndicator.build(RenkoIndicator.java:120)
	at com.definedge.buzzer.SBEvaluator.justProcessIndicators(SBEvaluator.java:67)
	at java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1144)""",

# 14
"""Strategy recursion error :1122:Custom Strategy
java.lang.StackOverflowError
	at com.definedge.strategy.CustomStrategy.execute(CustomStrategy.java:45)
	at com.definedge.strategy.CustomStrategy.execute(CustomStrategy.java:46)
	at com.definedge.strategy.CustomStrategy.execute(CustomStrategy.java:47)
	at com.definedge.strategy.CustomStrategy.execute(CustomStrategy.java:48)""",

# 15
"""File load failed :9090:Strategy Config
java.io.FileNotFoundException: strategy.json (No such file or directory)
	at java.io.FileInputStream.open0(Native Method)
	at java.io.FileInputStream.open(FileInputStream.java:195)
	at com.definedge.config.StrategyLoader.load(StrategyLoader.java:22)
	at com.definedge.buzzer.AlgoStrategyProcessor.init(AlgoStrategyProcessor.java:101)"""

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