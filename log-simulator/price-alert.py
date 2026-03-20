import logging
import random
import time

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [com.def.alert.PriceAlertService] (executor-thread-%(process)d) PRICEALERT - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# ---------------- INFO ----------------
infos = [

"Health check OK",
"Health check OK",

"UDPHB",
"UDPHB",

"Data initialization scheduler started",
"Performed scheduled initialization for NSE",
"Performed scheduled initialization for BSE",
"Performed scheduled initialization for NFO",

"Loading master for NSE",
"Loading master for BSE",
"Loading master for NFO",

"Master loaded for NSE Cnt:9161",
"Master loaded for BSE Cnt:12604",
"Master loaded for NFO Cnt:11023",

"Loading LTP for NSE",
"Loading LTP for BSE",
"Loading LTP for NFO",

"LTP loaded for NSE Cnt:7103",
"LTP loaded for BSE Cnt:11597",
"LTP loaded for NFO Cnt:10321",

"Market Timing NSE start 1773805500000 end 1773828010000",
"Market Timing BSE start 1773805500000 end 1773828010000",

"Price alert triggered for NIFTY at 18650",
"Price alert triggered for SBIN at 780",

"Publishing alert to notification service",
"Alert sent successfully to userId=10234"

]

# ---------------- WARN ----------------
warns = [

"""Query execution warning: Cassandra tombstone threshold exceeded
Read 5000 live rows and 5000 tombstone cells
	at com.dat.oss.driver.internal.core.cql.CqlRequestHandler.processWarnings(CqlRequestHandler.java:210)
	at com.dat.oss.driver.internal.core.cql.CqlRequestHandler.handleResponse(CqlRequestHandler.java:145)
	at io.netty.channel.AbstractChannelHandlerContext.invokeChannelRead(AbstractChannelHandlerContext.java:379)""",

"""High latency detected while loading master data
Execution time=4200 ms
	at com.def.buz.CassantraService.loadMaster(CassantraService.java:145)
	at com.def.alert.PriceAlertService.initialize(PriceAlertService.java:88)
	at java.lang.Thread.run(Thread.java:829)""",

"""Partial LTP data received for NSE
Missing values for 120 symbols
	at com.def.lis.TickListenerAdapter.loadLTP(TickListenerAdapter.java:212)
	at com.def.alert.PriceAlertService.initialize(PriceAlertService.java:102)
	at java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1144)""",

"""UDP heartbeat delay detected
Delay=5000 ms
	at com.def.lis.MulticastListener.receive(MulticastListener.java:88)
	at java.lang.Thread.run(Thread.java:829)""",

"""Retrying failed alert publish
Attempt=2 for userId=10234
	at com.def.alert.NotificationService.send(NotificationService.java:65)
	at com.def.alert.PriceAlertService.triggerAlert(PriceAlertService.java:145)
	at java.lang.Thread.run(Thread.java:829)"""

]

# ---------------- ERRORS ----------------
errors = [

# 1 Cassandra error
"""Failed to load master data for NSE
com.datastax.oss.driver.api.core.servererrors.ReadTimeoutException: Cassandra timeout
	at com.datastax.oss.driver.internal.core.cql.CqlRequestHandler.handleError(CqlRequestHandler.java:215)
	at com.datastax.oss.driver.internal.core.cql.CqlRequestHandler.handleResponse(CqlRequestHandler.java:145)
	at io.netty.channel.AbstractChannelHandlerContext.invokeChannelRead(AbstractChannelHandlerContext.java:379)
Caused by: java.net.SocketTimeoutException: Read timed out
	at java.net.SocketInputStream.socketRead0(Native Method)""",

# 2 NullPointer
"""Failed to trigger alert for SBIN
java.lang.NullPointerException: Cannot invoke "Double.doubleValue()" because "price" is null
	at com.def.alert.PriceAlertService.triggerAlert(PriceAlertService.java:145)
	at com.def.alert.PriceAlertService.processTick(PriceAlertService.java:102)
	at com.def.lis.TickListenerAdapter.dispatch(TickListenerAdapter.java:464)
	at java.lang.Thread.run(Thread.java:829)""",

# 3 Kafka error
"""Failed to publish alert to Kafka
org.apache.kafka.common.errors.TimeoutException: Topic alert-topic not available
	at org.apache.kafka.clients.NetworkClient.awaitMetadataUpdate(NetworkClient.java:912)
	at com.def.alert.NotificationService.publish(NotificationService.java:78)
	at com.def.alert.PriceAlertService.triggerAlert(PriceAlertService.java:145)
	at java.lang.Thread.run(Thread.java:829)""",

# 4 Index error
"""Error processing tick data for NIFTY
java.lang.IndexOutOfBoundsException: Index 120 out of bounds for length 100
	at java.util.ArrayList.get(ArrayList.java:427)
	at com.def.lis.TickListenerAdapter.process(TickListenerAdapter.java:312)
	at com.def.alert.PriceAlertService.processTick(PriceAlertService.java:102)
	at java.lang.Thread.run(Thread.java:829)""",

# 5 JSON error
"""Failed to parse alert configuration
com.fasterxml.jackson.core.JsonParseException: Unexpected character '{'
	at com.fasterxml.jackson.core.JsonParser._constructReadException(JsonParser.java:2648)
	at com.fasterxml.jackson.databind.ObjectMapper.readValue(ObjectMapper.java:3848)
	at com.def.alert.ConfigService.load(ConfigService.java:45)
	at java.lang.Thread.run(Thread.java:829)""",

# 6 DB connection error
"""Database connection failure while saving alert
java.sql.SQLNonTransientConnectionException: No operations allowed after connection closed
	at com.mysql.cj.jdbc.ConnectionImpl.prepareStatement(ConnectionImpl.java:1604)
	at com.def.alert.AlertRepository.save(AlertRepository.java:55)
	at com.def.alert.PriceAlertService.triggerAlert(PriceAlertService.java:145)
	at java.lang.Thread.run(Thread.java:829)""",

# 7 ClassCast
"""Invalid data type received for alert processing
java.lang.ClassCastException: java.lang.String cannot be cast to java.lang.Double
	at com.def.alert.PriceAlertService.processTick(PriceAlertService.java:102)
	at com.def.lis.TickListenerAdapter.dispatch(TickListenerAdapter.java:464)
	at java.lang.Thread.run(Thread.java:829)""",

# 8 OutOfMemory
"""Price alert service crashed
java.lang.OutOfMemoryError: Java heap space
	at java.util.Arrays.copyOf(Arrays.java:3332)
	at com.def.alert.PriceAlertService.processTick(PriceAlertService.java:102)
	at java.lang.Thread.run(Thread.java:829)""",

# 9 Scheduler error
"""Scheduler failed to initialize alert jobs
org.quartz.SchedulerException: Failed to start scheduler
	at org.quartz.impl.StdScheduler.start(StdScheduler.java:178)
	at com.def.sch.GlobalScheduledTask.start(GlobalScheduledTask.java:45)
	at java.lang.Thread.run(Thread.java:829)""",

# 10 Generic
"""Unexpected error in PriceAlertService
java.lang.IllegalStateException: Service not initialized
	at com.def.alert.PriceAlertService.processTick(PriceAlertService.java:102)
	at com.def.lis.TickListenerAdapter.dispatch(TickListenerAdapter.java:464)
	at java.lang.Thread.run(Thread.java:829)"""

]

# ---------------- LOOP ----------------
while True:

    r = random.randint(1, 10)

    if r <= 5:
        logging.info(random.choice(infos))

    elif r <= 7:
        logging.warning(random.choice(warns))

    else:
        logging.error(random.choice(errors))

    time.sleep(5)