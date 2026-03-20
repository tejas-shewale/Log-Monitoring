import logging
import random
import time

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [com.def.autotrader.FrontendService] (nio-8080-exec-%(process)d) AUTOTRADER-FRONTEND - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# ---------------- INFO ----------------
infos = [

# Kafka metadata
"[Producer clientId=producer-1] Resetting partition AutoTradeTopic-22 epoch",
"[Producer clientId=producer-1] Resetting partition AutoTradeTopic-1 epoch",

# User login
"CustLogin:1252708 from 2401:4900:9397:346d:81c1:aa9a:c613:a555",
"CustLogin:1248990 from 122.167.115.20",
"CustLogin:1266810 from 103.176.11.106",

# Strategy events
"Strategy Create : 17128",
"Strategy Create : 17129",
"Strategy Create : 17130",

"Strategy Start : 17130",
"Strategy Autostart : 17129",
"Strategy Edited : 17128",

# BOC events
"Boc strategy subscribe for id :10",
"Boc strategy unsubscribe for id :10",

# Audit logs
"Audit log Create : 16239",

# Kafka network
"[AdminClient clientId=adminclient-1] Node 2 disconnected",
"[AdminClient clientId=adminclient-1] Node 3 disconnected",

# Common service
"Invalid symbol for market: FUT, scrip: ABFRL-I",
"Invalid symbol for market: FUT, scrip: TATACHEM-I",

# General
"User session validated successfully",
"Frontend request processed successfully"

]

# ---------------- WARN ----------------
warns = [

"""o.s.w.s.r.ResourceHttpRequestHandler : Invalid URL detected
"Path represents URL or has url prefix"
	at org.springframework.web.servlet.resource.ResourceHttpRequestHandler.handleRequest(ResourceHttpRequestHandler.java:585)
	at org.springframework.web.servlet.DispatcherServlet.doDispatch(DispatcherServlet.java:1067)
	at org.springframework.web.servlet.FrameworkServlet.processRequest(FrameworkServlet.java:1006)""",

"""Kafka broker connection unstable
Node disconnected frequently
	at org.apache.kafka.clients.NetworkClient.handleDisconnections(NetworkClient.java:723)
	at org.apache.kafka.clients.NetworkClient.poll(NetworkClient.java:571)
	at java.lang.Thread.run(Thread.java:829)""",

"""Slow API response detected /strategy/create
Execution time=5200 ms
	at com.def.autotrader.FrontendService.handleRequest(FrontendService.java:112)
	at org.springframework.web.servlet.FrameworkServlet.processRequest(FrameworkServlet.java:1006)
	at java.lang.Thread.run(Thread.java:829)""",

"""Session nearing timeout for userId=1248990
	at com.def.autotrader.SessionManager.validate(SessionManager.java:88)
	at com.def.autotrader.FrontendService.handleRequest(FrontendService.java:112)
	at java.lang.Thread.run(Thread.java:829)"""

]

# ---------------- ERRORS ----------------
errors = [

# 1 NullPointer
"""Failed to process strategy request
java.lang.NullPointerException: Cannot invoke "Strategy.getId()" because "strategy" is null
	at com.def.autotrader.CustomerStrategyImpl.create(CustomerStrategyImpl.java:145)
	at com.def.autotrader.FrontendService.handleRequest(FrontendService.java:112)
	at org.springframework.web.servlet.FrameworkServlet.processRequest(FrameworkServlet.java:1006)
	at java.lang.Thread.run(Thread.java:829)""",

# 2 Kafka error
"""Kafka publish failed for AutoTradeTopic
org.apache.kafka.common.errors.TimeoutException: Topic not available
	at org.apache.kafka.clients.NetworkClient.awaitMetadataUpdate(NetworkClient.java:912)
	at org.apache.kafka.clients.producer.KafkaProducer.send(KafkaProducer.java:870)
	at com.def.autotrader.KafkaService.publish(KafkaService.java:78)
	at java.lang.Thread.run(Thread.java:829)""",

# 3 DB error
"""Database error while saving strategy
java.sql.SQLIntegrityConstraintViolationException: Duplicate entry '17130'
	at com.mysql.cj.jdbc.ClientPreparedStatement.executeInternal(ClientPreparedStatement.java:953)
	at com.def.autotrader.CustomerStrategyDao.save(CustomerStrategyDao.java:55)
	at com.def.autotrader.CustomerStrategyImpl.create(CustomerStrategyImpl.java:145)
	at java.lang.Thread.run(Thread.java:829)""",

# 4 Index error
"""Error while processing strategy list
java.lang.IndexOutOfBoundsException: Index 10 out of bounds for length 5
	at java.util.ArrayList.get(ArrayList.java:427)
	at com.def.autotrader.CustomerStrategyDao.getList(CustomerStrategyDao.java:67)
	at com.def.autotrader.FrontendService.handleRequest(FrontendService.java:112)
	at java.lang.Thread.run(Thread.java:829)""",

# 5 ClassCast
"""Invalid data type received from UI
java.lang.ClassCastException: java.lang.String cannot be cast to java.lang.Integer
	at com.def.autotrader.FrontendService.parseRequest(FrontendService.java:88)
	at com.def.autotrader.FrontendService.handleRequest(FrontendService.java:112)
	at java.lang.Thread.run(Thread.java:829)""",

# 6 Auth error
"""User authentication failed
org.springframework.security.authentication.BadCredentialsException: Invalid credentials
	at org.springframework.security.authentication.dao.DaoAuthenticationProvider.authenticate(DaoAuthenticationProvider.java:78)
	at com.def.autotrader.LoginServlet.login(LoginServlet.java:45)
	at java.lang.Thread.run(Thread.java:829)""",

# 7 OutOfMemory
"""Frontend service crashed
java.lang.OutOfMemoryError: Java heap space
	at java.util.Arrays.copyOf(Arrays.java:3332)
	at com.def.autotrader.FrontendService.handleRequest(FrontendService.java:112)
	at java.lang.Thread.run(Thread.java:829)""",

# 8 Illegal state
"""Illegal state during request processing
java.lang.IllegalStateException: Response already committed
	at org.apache.catalina.connector.ResponseFacade.sendError(ResponseFacade.java:456)
	at com.def.autotrader.FrontendService.handleRequest(FrontendService.java:112)
	at java.lang.Thread.run(Thread.java:829)""",

# 9 Network error
"""Network failure while connecting to backend
java.net.ConnectException: Connection refused
	at java.net.PlainSocketImpl.socketConnect(Native Method)
	at com.def.autotrader.ApiClient.call(ApiClient.java:66)
	at com.def.autotrader.FrontendService.handleRequest(FrontendService.java:112)
	at java.lang.Thread.run(Thread.java:829)""",

# 10 Generic
"""Unexpected error in frontend service
java.lang.RuntimeException: Unknown failure
	at com.def.autotrader.FrontendService.handleRequest(FrontendService.java:112)
	at org.springframework.web.servlet.FrameworkServlet.processRequest(FrameworkServlet.java:1006)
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