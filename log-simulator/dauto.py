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
"Entry1:1859 PF:PHOENIXLTD-I 1M: 120226 15:28:00 :O:1781.30:H:1783.70:L:1781.30:C:1783.70",
"Exit1:7682 OHLC:SYNGENE 1M: 120226 15:28:00 :O:446.50:H:446.50:L:445.40:C:445.55",
"Entry1:1859 PF:POWERINDIA-I 1M: 120226 15:28:00 :O:22781.00:H:22781.00:L:22781.00:C:22781.00",
"Entry1:7682 OHLC:KFINTECH 1M: 120226 15:28:00 :O:983.20:H:983.90:L:983.00:C:983.70",
"Processed Candle:NSE:Tue Jan 13 09:19:00 IST 2026:733",
"TPACK:NSE:125000",
"Health check OK"
]

warns = [

"Criteria:8183:WIPRO:2026-02-24:CE:LEVEL:1:219.14:No strike price found in specified range",

]

errors = [

"""EOD Filter check failed :4756:D SMART SELL:KPITTECH-I:null""",

"""Condition evaluation failed :1108:Stradle point and figure:TICK:PANDF:NIFTY 24-Feb-2026 CE 25900: java.lang.ArrayIndexOutOfBoundsException""",

"""Condition evaluation failed :3040:Options Buy CE:ONE_MIN:CANDLE:NIFTY 13-Jan-2026 CE 25600: java.lang.IndexOutOfBoundsException: Index 250 out of bounds for length 250""",

"""Condition evaluation failed :2442:stock_equity:ONE_MIN:RENKO:AIIL: java.lang.IndexOutOfBoundsException: index=3598, currIdx=5713, capacity=1000""",

"""Condition evaluation failed :2128:Mid Buy PE:ONE_MIN:RENKO:NIFTY MID SELECT: java.lang.ClassCastException: class com.definedge.buzzer.CircularBufferList cannot be cast to class com.definedge.charts.IRenkoPoint""",

"""ERROR [com.def.buz.AlgoStrategyProcessor] (M-NFO-11) Condition evaluation failed :4779:P&F Short POS:DAILY:PANDF:INFY-I: java.lang.IndexOutOfBoundsException: index=332, currIdx=590, capacity=250
	at com.definedge.buzzer.CircularBufferList.get(CircularBufferList.java:43)
	at com.definedge.indicators.DSmartLineIndicatorPFCalculator.getPointValuesAt(DSmartLineIndicatorPFCalculator.java:74)
	at com.definedge.buzzer.SBIndicatorConditionEvaluator.justProcess(SBIndicatorConditionEvaluator.java:113)
	at com.definedge.buzzer.SBEvaluator.justProcessIndicators(SBEvaluator.java:67)
	at com.definedge.buzzer.AlgoStrategyProcessor.evaluateStrategy(AlgoStrategyProcessor.java:246)
	at com.definedge.buzzer.AbstractStrategyProcessor.processCandle(AbstractStrategyProcessor.java:1901)
	at com.definedge.listener.TickListenerAdapter.dispatchMinute(TickListenerAdapter.java:464)
	at com.definedge.listener.TickListenerAdapter.lambda$miniteChanged$2(TickListenerAdapter.java:440)
	at java.base/java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1144)
	at java.base/java.util.concurrent.ThreadPoolExecutor$Worker.run(ThreadPoolExecutor.java:642)
	at java.base/java.lang.VirtualThread.run(VirtualThread.java:329)""",
    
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