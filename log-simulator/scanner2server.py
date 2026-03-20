import logging
import random
import time

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [Server_Worker-%(process)d] SCANNER2SERVER - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

infos = [

"c.d.j.ScannerJob {} : Schedule Scan NFO FireTime Tue Feb 24 08:00:21 IST 2026",
"c.d.j.ScannerJob {} : Schedule Scan BSE FireTime Tue Feb 24 08:00:21 IST 2026",

"c.d.s.s.ScannerService {} : Start Scan NSE 25 symbols with first symbol FMCGIETF",
"c.d.s.s.ScannerService {} : Start Scan NSE 25 symbols with first symbol GSEC10ABSL",

"c.d.s.s.ScannerService {} : Processing symbol NIFTY 24FEB CE 18000",
"c.d.s.s.ScannerService {} : Processing symbol BANKNIFTY 24FEB PE 42000",

"c.d.s.s.ScannerService {} : Completed Scan NSE batch size=25 duration=152ms",
"c.d.s.s.ScannerService {} : Completed Scan BSE batch size=18 duration=98ms",

"o.q.c.QuartzScheduler {} : Job executed successfully ScannerJob:NFO",
"o.q.c.QuartzScheduler {} : Trigger fired for ScannerJob:BSE",

"c.d.s.s.ScannerService {} : Filter applied RSI > 60 symbols found=12",
"c.d.s.s.ScannerService {} : Pattern matched BreakoutStrategy symbols=5",

"c.d.s.s.ScannerService {} : Sending results to downstream service",
"c.d.s.s.ScannerService {} : Results published to Kafka topic=scanner-output",

"Health check OK",
"Scheduler heartbeat alive worker=Server_Worker"

]

warns = [

"""o.q.i.j.JobStoreTX {} : Failed to override connection auto commit/transaction isolation.
com.mysql.cj.jdbc.exceptions.CommunicationsException: The last packet successfully received from the server was 62777433 ms ago.
You should consider increasing timeout values or enabling autoReconnect=true
	at com.mysql.cj.jdbc.ConnectionImpl.setAutoCommit(ConnectionImpl.java:2100)
	at org.quartz.impl.jdbcjobstore.JobStoreTX.executeInLock(JobStoreTX.java:93)
	at org.quartz.impl.jdbcjobstore.JobStoreSupport.executeInNonManagedTXLock(JobStoreSupport.java:3857)""",

"""c.m.v.c.i.NewPooledConnection {} : [c3p0] A PooledConnection that has already signalled a Connection error is still in use!
	at com.mchange.v2.c3p0.impl.NewPooledConnection.markBroken(NewPooledConnection.java:312)
	at com.mchange.v2.c3p0.impl.C3P0PooledConnectionPool$1PooledConnectionResourcePoolManager.markBroken(C3P0PooledConnectionPool.java:399)
	at com.mchange.v2.resourcepool.BasicResourcePool.markBroken(BasicResourcePool.java:1043)
	at com.mchange.v2.resourcepool.BasicResourcePool.checkinResource(BasicResourcePool.java:712)""",

"""c.m.v.c.i.NewPooledConnection {} : [c3p0] Another error has occurred [ java.sql.SQLException: No operations allowed after statement closed. ]
This will not be reported to listeners!
	at com.mchange.v2.c3p0.impl.NewProxyStatement.execute(NewProxyStatement.java:123)
	at com.definedge.scanner.dao.ScannerDAO.executeQuery(ScannerDAO.java:78)
	at com.definedge.scanner.service.ScannerService.scanSymbols(ScannerService.java:245)""",

"""o.q.c.QuartzScheduler {} : Scheduler running but DB latency detected
Current DB response time=3200 ms
	at org.quartz.impl.jdbcjobstore.JobStoreSupport.getConnection(JobStoreSupport.java:791)
	at org.quartz.impl.jdbcjobstore.JobStoreSupport.executeInNonManagedTXLock(JobStoreSupport.java:3844)
	at org.quartz.core.QuartzSchedulerThread.run(QuartzSchedulerThread.java:353)""",

"""c.d.s.s.ScannerService {} : Partial scan completed due to missing symbols
Expected=25, Processed=18
	at com.definedge.scanner.service.ScannerService.scanSymbols(ScannerService.java:245)
	at com.definedge.job.ScannerJob.execute(ScannerJob.java:57)
	at org.quartz.core.JobRunShell.run(JobRunShell.java:202)"""

]


errors = [

# 1
"""o.q.c.ErrorLogger {} : An error occurred while firing triggers
org.quartz.impl.jdbcjobstore.LockException: Failure obtaining db row lock
	at org.quartz.impl.jdbcjobstore.StdRowLockSemaphore.executeSQL(StdRowLockSemaphore.java:184)
	at org.quartz.impl.jdbcjobstore.DBSemaphore.obtainLock(DBSemaphore.java:113)
	at org.quartz.impl.jdbcjobstore.JobStoreSupport.executeInNonManagedTXLock(JobStoreSupport.java:3857)
Caused by: java.sql.SQLException: PreparedStatement error
	at com.mchange.v2.c3p0.stmt.GooGooStatementCache.acquireStatement(GooGooStatementCache.java:571)
Caused by: java.sql.SQLNonTransientConnectionException: No operations allowed after connection closed.""",

# 2
"""o.q.i.j.JobStoreTX {} : Couldn't rollback jdbc connection
java.sql.SQLNonTransientConnectionException: No operations allowed after connection closed
	at com.mysql.cj.jdbc.ConnectionImpl.rollback(ConnectionImpl.java:1974)
	at com.mchange.v2.c3p0.impl.NewProxyConnection.rollback(NewProxyConnection.java:1033)
	at org.quartz.impl.jdbcjobstore.JobStoreSupport.rollbackConnection(JobStoreSupport.java:3727)
Caused by: com.mysql.cj.exceptions.ConnectionIsClosedException
	at com.mysql.cj.NativeSession.checkClosed(NativeSession.java:929)""",

# 3
"""c.d.j.ScannerJob {} : Failed to schedule scanner job
org.quartz.impl.jdbcjobstore.LockException: Failure obtaining db row lock
	at org.quartz.impl.jdbcjobstore.StdRowLockSemaphore.executeSQL(StdRowLockSemaphore.java:184)
	at org.quartz.impl.jdbcjobstore.JobStoreSupport.storeJobAndTrigger(JobStoreSupport.java:1063)
	at org.quartz.core.QuartzScheduler.scheduleJob(QuartzScheduler.java:855)
	at com.definedge.job.ScannerJob.execute(ScannerJob.java:57)""",

# 4
"""o.q.i.j.JobStoreTX {} : Failed to obtain DB connection
org.quartz.JobPersistenceException: Couldn't retrieve connection from datasource
	at org.quartz.impl.jdbcjobstore.JobStoreSupport.getConnection(JobStoreSupport.java:791)
Caused by: com.mysql.cj.jdbc.exceptions.CommunicationsException: Communications link failure
	at com.mysql.cj.jdbc.ConnectionImpl.connectOneTryOnly(ConnectionImpl.java:958)
Caused by: java.net.SocketTimeoutException: Read timed out""",

# 5
"""c.d.s.s.ScannerService {} : Failed to process NSE scanner batch
java.lang.NullPointerException: Cannot invoke "java.util.List.size()" because "symbols" is null
	at com.definedge.scanner.service.ScannerService.scanSymbols(ScannerService.java:245)
	at com.definedge.scanner.service.ScannerService.startScan(ScannerService.java:178)
	at com.definedge.job.ScannerJob.execute(ScannerJob.java:57)""",

# 6
"""c.d.s.s.ScannerService {} : Error while processing symbol BANKNIFTY
java.lang.IndexOutOfBoundsException: Index 50 out of bounds for length 25
	at java.util.ArrayList.get(ArrayList.java:427)
	at com.definedge.scanner.service.ScannerService.scanSymbols(ScannerService.java:245)
	at com.definedge.job.ScannerJob.execute(ScannerJob.java:57)""",

# 7
"""c.d.s.s.ScannerService {} : Pattern evaluation failed RSI Strategy
java.lang.ClassCastException: Cannot cast object to Indicator
	at com.definedge.scanner.strategy.RSIStrategy.evaluate(RSIStrategy.java:88)
	at com.definedge.scanner.service.ScannerService.scanSymbols(ScannerService.java:245)
	at java.lang.Thread.run(Thread.java:829)""",

# 8
"""o.q.c.QuartzSchedulerThread {} : Scheduler thread crashed
java.lang.OutOfMemoryError: Java heap space
	at java.util.Arrays.copyOf(Arrays.java:3332)
	at org.quartz.core.QuartzSchedulerThread.run(QuartzSchedulerThread.java:353)
	at java.lang.Thread.run(Thread.java:829)""",

# 9
"""c.d.s.s.ScannerService {} : Kafka publish failed
org.apache.kafka.common.errors.TimeoutException: Topic scanner-output not available
	at org.apache.kafka.clients.NetworkClient.awaitMetadataUpdate(NetworkClient.java:912)
	at com.definedge.scanner.service.ScannerService.publish(ScannerService.java:188)
	at java.lang.Thread.run(Thread.java:829)""",

# 10
"""c.d.j.ScannerJob {} : Unexpected exception during execution
java.lang.IllegalStateException: Scheduler already shutdown
	at org.quartz.core.QuartzScheduler.validateState(QuartzScheduler.java:742)
	at org.quartz.core.QuartzScheduler.scheduleJob(QuartzScheduler.java:855)
	at com.definedge.job.ScannerJob.execute(ScannerJob.java:57)"""

]

while True:

    r = random.randint(1,10)

    if r <= 5:
        logging.info(random.choice(infos))

    elif r <= 8:
        logging.warning(random.choice(warns))

    else:
        logging.error(random.choice(errors))

    time.sleep(5)