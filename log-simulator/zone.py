import logging
import random
import time

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [http-nio-8080-exec-%(process)d] ZONEWEB - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# ---------------- INFO LOGS ----------------
infos = [

"User login successful for userId=10234, sessionId=ZXCASD123",
"Fetching watchlist for userId=10234",
"Watchlist loaded successfully with 25 symbols",
"Initializing Cassandra connection with hosts=10.0.5.42",
"Kafka consumer connected to topic=market-data",
"HTTP request received GET /api/watchlist",
"Response sent with status=200 in 120ms",
"Hibernate session opened successfully",
"Executing query: SELECT * FROM users WHERE id=10234",
"SchemaUpdate:230 HHH000396: Updating schema",
"Cache refreshed for market indices",
"User logout successful for userId=10234"

]

# ---------------- WARN LOGS ----------------
warns = [

"""HHH015016: Deprecated PersistenceProvider detected
	at org.hibernate.ejb.HibernatePersistence.createContainerEntityManagerFactory(HibernatePersistence.java:58)""",

"""Connection pool nearing limit. Active connections=48, Max=50
	at com.mchange.v2.c3p0.impl.AbstractPoolBackedDataSource.getConnection(AbstractPoolBackedDataSource.java:140)""",

"""Slow query detected: execution time 5021 ms
Query: SELECT * FROM watchlist WHERE user_id=10234""",

"""Retrying failed API call to /scanner service
	at com.definedge.zone.service.ScannerService.callScanner(ScannerService.java:132)""",

"""Kafka consumer lag detected for topic=market-data
Current lag=1200 messages""",

"""Session timeout warning for userId=10234
	at com.definedge.zone.security.SessionManager.validateSession(SessionManager.java:88)"""

]

# ---------------- ERROR LOGS ----------------
errors = [

# 1
"""org.hibernate.exception.JDBCConnectionException: Could not open connection
	at org.hibernate.engine.jdbc.spi.SqlExceptionHelper.convert(SqlExceptionHelper.java:109)
	at org.hibernate.engine.jdbc.internal.JdbcCoordinatorImpl.acquireConnection(JdbcCoordinatorImpl.java:164)
	at org.hibernate.engine.jdbc.internal.JdbcCoordinatorImpl.getConnection(JdbcCoordinatorImpl.java:127)
Caused by: com.mysql.cj.jdbc.exceptions.CommunicationsException: Communications link failure
	at com.mysql.cj.jdbc.ConnectionImpl.connectOneTryOnly(ConnectionImpl.java:958)
Caused by: java.net.ConnectException: Connection refused
	at java.net.PlainSocketImpl.socketConnect(Native Method)""",

# 2
"""java.lang.NullPointerException: Cannot invoke "java.util.List.size()" because "watchlist" is null
	at com.definedge.zone.service.WatchlistService.loadWatchlist(WatchlistService.java:212)
	at com.definedge.zone.controller.ZoneController.getWatchlist(ZoneController.java:88)
	at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
	at org.springframework.web.method.support.InvocableHandlerMethod.doInvoke(InvocableHandlerMethod.java:205)
	at org.springframework.web.servlet.FrameworkServlet.processRequest(FrameworkServlet.java:1006)""",

# 3
"""java.sql.SQLSyntaxErrorException: Unknown column 'user_namee' in 'field list'
	at com.mysql.cj.jdbc.ClientPreparedStatement.executeInternal(ClientPreparedStatement.java:953)
	at com.mysql.cj.jdbc.ClientPreparedStatement.executeQuery(ClientPreparedStatement.java:1003)
	at org.hibernate.loader.Loader.doList(Loader.java:2557)
	at org.hibernate.loader.Loader.listIgnoreQueryCache(Loader.java:2386)
	at org.hibernate.loader.Loader.list(Loader.java:2371)""",

# 4
"""org.springframework.beans.factory.BeanCreationException: Error creating bean with name 'dataSource'
	at org.springframework.beans.factory.support.AbstractAutowireCapableBeanFactory.createBean(AbstractAutowireCapableBeanFactory.java:613)
	at org.springframework.context.support.AbstractApplicationContext.refresh(AbstractApplicationContext.java:544)
Caused by: java.sql.SQLException: Access denied for user 'root'@'localhost'
	at com.mysql.cj.jdbc.ConnectionImpl.createNewIO(ConnectionImpl.java:828)
	at com.mysql.cj.jdbc.ConnectionImpl.connectOneTryOnly(ConnectionImpl.java:958)
	at com.mysql.cj.jdbc.ConnectionImpl.<init>(ConnectionImpl.java:448)""",

# 5
"""org.hibernate.TransactionException: rollback failed
	at org.hibernate.engine.transaction.internal.jdbc.JdbcTransaction.rollback(JdbcTransaction.java:156)
	at org.hibernate.internal.SessionImpl.rollback(SessionImpl.java:1803)
Caused by: java.sql.SQLNonTransientConnectionException: No operations allowed after connection closed.
	at com.mysql.cj.jdbc.ConnectionImpl.rollback(ConnectionImpl.java:1974)
	at com.mchange.v2.c3p0.impl.NewProxyConnection.rollback(NewProxyConnection.java:1033)""",

# 6
"""java.lang.OutOfMemoryError: Java heap space
	at java.util.Arrays.copyOf(Arrays.java:3332)
	at java.lang.AbstractStringBuilder.expandCapacity(AbstractStringBuilder.java:137)
	at java.lang.StringBuilder.append(StringBuilder.java:169)
	at com.definedge.zone.service.DataService.processLargeData(DataService.java:145)
	at com.definedge.zone.service.DataService.loadData(DataService.java:98)""",

# 7
"""org.apache.kafka.common.errors.TimeoutException: Failed to update metadata after 60000 ms
	at org.apache.kafka.clients.NetworkClient.awaitMetadataUpdate(NetworkClient.java:912)
	at org.apache.kafka.clients.consumer.KafkaConsumer.poll(KafkaConsumer.java:1225)
	at com.definedge.zone.kafka.ConsumerService.consume(ConsumerService.java:88)
	at com.definedge.zone.kafka.ConsumerService.run(ConsumerService.java:52)
	at java.lang.Thread.run(Thread.java:829)""",

# 8
"""org.springframework.web.client.ResourceAccessException: I/O error on POST request
	at org.springframework.web.client.RestTemplate.doExecute(RestTemplate.java:785)
	at org.springframework.web.client.RestTemplate.execute(RestTemplate.java:711)
Caused by: java.net.SocketTimeoutException: Read timed out
	at java.net.SocketInputStream.socketRead0(Native Method)
	at java.net.SocketInputStream.read(SocketInputStream.java:159)
	at java.net.SocketInputStream.read(SocketInputStream.java:130)""",

# 9
"""java.lang.ClassCastException: java.lang.String cannot be cast to java.lang.Integer
	at com.definedge.zone.service.UserService.getUser(UserService.java:54)
	at com.definedge.zone.controller.UserController.getUser(UserController.java:42)
	at org.springframework.web.method.support.InvocableHandlerMethod.invokeForRequest(InvocableHandlerMethod.java:142)
	at org.springframework.web.servlet.mvc.method.annotation.RequestMappingHandlerAdapter.invokeHandlerMethod(RequestMappingHandlerAdapter.java:890)""",

# 10
"""java.lang.IndexOutOfBoundsException: Index 10 out of bounds for length 5
	at java.util.ArrayList.get(ArrayList.java:427)
	at com.definedge.zone.service.ListService.getItem(ListService.java:67)
	at com.definedge.zone.controller.ListController.getItem(ListController.java:32)
	at org.springframework.web.servlet.FrameworkServlet.processRequest(FrameworkServlet.java:1006)""",

# 11
"""org.hibernate.LazyInitializationException: could not initialize proxy - no Session
	at org.hibernate.proxy.AbstractLazyInitializer.initialize(AbstractLazyInitializer.java:170)
	at org.hibernate.proxy.AbstractLazyInitializer.getImplementation(AbstractLazyInitializer.java:309)
	at org.hibernate.proxy.pojo.bytebuddy.ByteBuddyInterceptor.intercept(ByteBuddyInterceptor.java:45)
	at com.definedge.zone.model.User$HibernateProxy.getOrders(User.java)""",

# 12
"""java.sql.SQLException: Deadlock found when trying to get lock; try restarting transaction
	at com.mysql.cj.jdbc.exceptions.SQLError.createSQLException(SQLError.java:120)
	at com.mysql.cj.jdbc.ClientPreparedStatement.executeInternal(ClientPreparedStatement.java:953)
	at com.mysql.cj.jdbc.ClientPreparedStatement.executeUpdateInternal(ClientPreparedStatement.java:1092)
	at org.hibernate.engine.jdbc.internal.ResultSetReturnImpl.executeUpdate(ResultSetReturnImpl.java:175)""",

# 13
"""org.springframework.security.authentication.BadCredentialsException: Bad credentials
	at org.springframework.security.authentication.dao.DaoAuthenticationProvider.additionalAuthenticationChecks(DaoAuthenticationProvider.java:78)
	at org.springframework.security.authentication.ProviderManager.authenticate(ProviderManager.java:182)
	at com.definedge.zone.security.AuthService.login(AuthService.java:45)
	at com.definedge.zone.controller.AuthController.login(AuthController.java:33)""",

# 14
"""java.io.FileNotFoundException: config.properties (No such file or directory)
	at java.io.FileInputStream.open0(Native Method)
	at java.io.FileInputStream.open(FileInputStream.java:195)
	at java.io.FileInputStream.<init>(FileInputStream.java:138)
	at com.definedge.zone.config.ConfigLoader.load(ConfigLoader.java:22)""",

# 15
"""java.lang.StackOverflowError
	at com.definedge.zone.service.RecursiveService.call(RecursiveService.java:45)
	at com.definedge.zone.service.RecursiveService.call(RecursiveService.java:46)
	at com.definedge.zone.service.RecursiveService.call(RecursiveService.java:47)
	at com.definedge.zone.service.RecursiveService.call(RecursiveService.java:48)
	at com.definedge.zone.service.RecursiveService.call(RecursiveService.java:49)"""

]

# ---------------- MAIN LOOP ----------------
while True:

    r = random.randint(1, 12)

    if r <= 6:
        logging.info(random.choice(infos))

    elif r <= 9:
        logging.warning(random.choice(warns))

    else:
        logging.error(random.choice(errors))

    time.sleep(5)