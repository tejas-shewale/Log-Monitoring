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
"c.d.s.s.ScannerService {} : Start Scan NSE 25 symbols with first symbol HDFCPSUBK",
"c.d.s.s.ScannerService {} : Start Scan NSE 25 symbols with first symbol LIQUIDBETF"

]

warns = [

"""o.q.i.j.JobStoreTX {} : Failed to override connection auto commit/transaction isolation.
com.mysql.cj.jdbc.exceptions.CommunicationsException: The last packet successfully received from the server was 62777433 milliseconds ago.
You should consider increasing the server configured values for client timeouts or using autoReconnect=true""",

"""c.m.v.c.i.NewPooledConnection {} : [c3p0] A PooledConnection that has already signalled a Connection error is still in use!""",

"""c.m.v.c.i.NewPooledConnection {} : [c3p0] Another error has occurred [ java.sql.SQLException: No operations allowed after statement closed. ] which will not be reported to listeners!"""

]

errors = [

"""o.q.c.ErrorLogger {} : An error occurred while firing triggers '[Trigger 'DefBatch.NFOScannerJob:2fd50590-8cd2-4a8b-b30f-7f0b5031f6f4']'
org.quartz.impl.jdbcjobstore.LockException: Failure obtaining db row lock: A problem occurred while trying to acquire a cached PreparedStatement in a background thread.
	at org.quartz.impl.jdbcjobstore.StdRowLockSemaphore.executeSQL(StdRowLockSemaphore.java:184)
	at org.quartz.impl.jdbcjobstore.DBSemaphore.obtainLock(DBSemaphore.java:113)
	at org.quartz.impl.jdbcjobstore.JobStoreSupport.executeInNonManagedTXLock(JobStoreSupport.java:3857)
	at org.quartz.impl.jdbcjobstore.JobStoreSupport.triggersFired(JobStoreSupport.java:2977)
	at org.quartz.core.QuartzSchedulerThread.run(QuartzSchedulerThread.java:353)
Caused by: java.sql.SQLException: A problem occurred while trying to acquire a cached PreparedStatement in a background thread.
	at com.mchange.v2.c3p0.stmt.GooGooStatementCache.acquireStatement(GooGooStatementCache.java:571)
	at com.mchange.v2.c3p0.impl.NewPooledConnection.checkoutStatement(NewPooledConnection.java:321)
	at com.mchange.v2.c3p0.impl.NewProxyConnection.prepareStatement(NewProxyConnection.java:553)
Caused by: java.sql.SQLNonTransientConnectionException: No operations allowed after connection closed.""",

"""o.q.i.j.JobStoreTX {} : Couldn't rollback jdbc connection. No operations allowed after connection closed.
java.sql.SQLNonTransientConnectionException: No operations allowed after connection closed.
	at com.mysql.cj.jdbc.ConnectionImpl.rollback(ConnectionImpl.java:1974)
	at com.mchange.v2.c3p0.impl.NewProxyConnection.rollback(NewProxyConnection.java:1033)
	at org.quartz.impl.jdbcjobstore.JobStoreSupport.rollbackConnection(JobStoreSupport.java:3727)
	at org.quartz.impl.jdbcjobstore.JobStoreSupport.executeInNonManagedTXLock(JobStoreSupport.java:3886)
	at org.quartz.impl.jdbcjobstore.JobStoreTX.executeInLock(JobStoreTX.java:93)
Caused by: com.mysql.cj.exceptions.ConnectionIsClosedException: No operations allowed after connection closed.
	at com.mysql.cj.NativeSession.checkClosed(NativeSession.java:929)
	at com.mysql.cj.jdbc.ConnectionImpl.checkClosed(ConnectionImpl.java:565)
	at com.mysql.cj.jdbc.ConnectionImpl.rollback(ConnectionImpl.java:1925)""",

"""c.d.j.ScannerJob {} : Failed to schedule scanner job
org.quartz.impl.jdbcjobstore.LockException: Failure obtaining db row lock: A problem occurred while trying to acquire a cached PreparedStatement in a background thread.
	at org.quartz.impl.jdbcjobstore.StdRowLockSemaphore.executeSQL(StdRowLockSemaphore.java:184)
	at org.quartz.impl.jdbcjobstore.DBSemaphore.obtainLock(DBSemaphore.java:113)
	at org.quartz.impl.jdbcjobstore.JobStoreSupport.executeInNonManagedTXLock(JobStoreSupport.java:3857)
	at org.quartz.impl.jdbcjobstore.JobStoreTX.executeInLock(JobStoreTX.java:93)
	at org.quartz.impl.jdbcjobstore.JobStoreSupport.storeJobAndTrigger(JobStoreSupport.java:1063)
	at org.quartz.core.QuartzScheduler.scheduleJob(QuartzScheduler.java:855)
	at org.quartz.impl.StdScheduler.scheduleJob(StdScheduler.java:249)
	at com.definedge.job.ScannerJob.execute(ScannerJob.java:57)
	at org.quartz.core.JobRunShell.run(JobRunShell.java:202)
	at org.quartz.simpl.SimpleThreadPool$WorkerThread.run(SimpleThreadPool.java:573)""",

"""o.q.i.j.JobStoreTX {} : Failed to obtain DB connection for trigger execution
org.quartz.JobPersistenceException: Couldn't retrieve connection from datasource
	at org.quartz.impl.jdbcjobstore.JobStoreSupport.getConnection(JobStoreSupport.java:791)
	at org.quartz.impl.jdbcjobstore.JobStoreSupport.executeInNonManagedTXLock(JobStoreSupport.java:3844)
	at org.quartz.impl.jdbcjobstore.JobStoreSupport.triggersFired(JobStoreSupport.java:2977)
	at org.quartz.core.QuartzSchedulerThread.run(QuartzSchedulerThread.java:353)
Caused by: com.mysql.cj.jdbc.exceptions.CommunicationsException: Communications link failure
	at com.mysql.cj.jdbc.exceptions.SQLError.createCommunicationsException(SQLError.java:165)
	at com.mysql.cj.jdbc.ConnectionImpl.connectOneTryOnly(ConnectionImpl.java:958)
	at com.mysql.cj.jdbc.ConnectionImpl.createNewIO(ConnectionImpl.java:828)
Caused by: java.net.SocketTimeoutException: Read timed out""",

"""c.d.s.s.ScannerService {} : Failed to process NSE scanner batch
java.lang.NullPointerException: Cannot invoke "java.util.List.size()" because "symbols" is null
	at com.definedge.scanner.service.ScannerService.scanSymbols(ScannerService.java:245)
	at com.definedge.scanner.service.ScannerService.startScan(ScannerService.java:178)
	at com.definedge.job.ScannerJob.execute(ScannerJob.java:57)
	at org.quartz.core.JobRunShell.run(JobRunShell.java:202)
	at org.quartz.simpl.SimpleThreadPool$WorkerThread.run(SimpleThreadPool.java:573)"""

]

while True:

    r = random.randint(1,10)

    if r <= 5:
        logging.info(random.choice(infos))

    elif r <= 8:
        logging.warning(random.choice(warns))

    else:
        logging.error(random.choice(errors))

    time.sleep(2)