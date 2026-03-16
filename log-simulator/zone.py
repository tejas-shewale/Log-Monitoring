import logging
import random
import time

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [http-nio-8080-exec-%(process)d] ZONE - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

infos = [
"LoginServlet:176 CustLogin = 1266671 From 103.79.252.47dc - CustLogin = 1266671 From 103.79.252.47",
"LoginServlet:176 CustLogin = 1253287 From 122.164.35.113dc - CustLogin = 1253287 From 122.164.35.113",
"LoginServlet:176 CustLogin = 1260354 From 2401:4900:881c:4d6:788d:f070:db5b:4eb6dc - CustLogin = 1260354 From 2401:4900:881c:4d6:788d:f070:db5b:4eb6",
"LoginServlet:176 CustLogin = 1280135 From 103.185.174.231dc - CustLogin = 1280135 From 103.185.174.231",
"LoginServlet:176 CustLogin = 1244713 From 103.189.143.232dc - CustLogin = 1244713 From 103.189.143.232",
"MarketTimingFetcher:73 Market Timing NSE start 1773373500000 end 1773396010000 candle time 1773373500000 Consume flag: 1"
]

warns = [
"OmsServiceBean:97 There was error fetching watchlist for : Invalid Input : The scrips you're trying to add are already in the Market Watch or it's Invalid Scrip.dc - There was error fetching watchlist for : Invalid Input : The scrips you're trying to add are already in the Market Watch or it's Invalid Scrip.",
"CqlRequestHandler:400 Query '[1 values] SELECT SYMUNQNAME,SYMNAME,SCRIPCODE FROM MASTER WHERE EXCHANGECODE=?' generated server side warning(s): Read 5000 live rows and 5000 tombstone cells",
"CqlRequestHandler:400 Query '[1 values] SELECT SYMUNQNAME,SYMNAME,SCRIPCODE FROM MASTER WHERE EXCHANGECODE=?' generated server side warning(s): Read 5000 live rows and 5000 tombstone cells (see tombstone_warn_threshold)"
]

errors = [

"""BuzzerListServlet:37 Failed to verify JWT JWT expired 10267576 milliseconds ago at 2026-03-12T10:47:22.000Z. Current time: 2026-03-12T13:38:29.576Z. Allowed clock skew: 0 milliseconds.dc - Failed to verify JWT JWT expired 10267576 milliseconds ago at 2026-03-12T10:47:22.000Z. Current time: 2026-03-12T13:38:29.576Z. Allowed clock skew: 0 milliseconds.""",

"""DataAnalysisBean:4415 Failed to get result for Ohlc System Matrix1832:NSE:MPHASIS
java.lang.NullPointerException
	at com.definedge.core.server.DataAnalysisBean.processOhlcSystemMatrix(DataAnalysisBean.java:4403)
	at com.definedge.servlet.UserServiceImpl.processOhlcSystemMatrix(UserServiceImpl.java:2048)
	at java.base/java.lang.reflect.Method.invoke(Unknown Source)
	at com.google.gwt.user.server.rpc.RPC.invokeAndEncodeResponse(RPC.java:587)
	at javax.servlet.http.HttpServlet.service(HttpServlet.java:623)""",

"""OmsServiceBean:125 Failed to get watchlist names:1247868dc - Failed to get watchlist names:1247868
org.json.simple.parser.ParseException: Unexpected character (<) at position 0.
	at org.json.simple.parser.JSONParser.parse(JSONParser.java:118)
	at com.definedge.core.server.OmsServiceBean.getWatchlistNames(OmsServiceBean.java:112)
	at com.definedge.servlet.UserServiceImpl.getAllWatchList(UserServiceImpl.java:3876)""",

"""MasterScannerServiceBean:7973 Error in processMTF()dc - Error in processMTF()
java.lang.NullPointerException
	at com.definedge.core.server.MasterScannerServiceBean.processMTF(MasterScannerServiceBean.java:7901)
	at com.definedge.core.server.MasterScannerServiceBean.processMasterScanner(MasterScannerServiceBean.java:2553)
	at com.definedge.servlet.MasterScannerApiServlet.doPost(MasterScannerApiServlet.java:227)""",


    """2026-03-14 15:45:13 ERROR [http-nio-8080-exec-171] DataAnalysisBean:15815 Failed to get LTP for FUT:PIDILITIND 30 Mar 2026:dc - Failed to get LTP for FUT:PIDILITIND 30 Mar 2026:
com.datastax.oss.driver.api.core.type.codec.CodecNotFoundException: Codec not found for requested operation: [INT <-> java.lang.String]
	at com.datastax.oss.driver.internal.core.type.codec.registry.CachingCodecRegistry.createCodec(CachingCodecRegistry.java:667)
	at com.datastax.oss.driver.internal.core.type.codec.registry.DefaultCodecRegistry$1.load(DefaultCodecRegistry.java:97)
	at com.datastax.oss.driver.internal.core.type.codec.registry.DefaultCodecRegistry$1.load(DefaultCodecRegistry.java:94)
	at com.datastax.oss.driver.shaded.guava.common.cache.LocalCache$LoadingValueReference.loadFuture(LocalCache.java:3527)
	at com.datastax.oss.driver.shaded.guava.common.cache.LocalCache$Segment.loadSync(LocalCache.java:2276)
	at com.datastax.oss.driver.shaded.guava.common.cache.LocalCache$Segment.lockedGetOrLoad(LocalCache.java:2154)
	at com.datastax.oss.driver.shaded.guava.common.cache.LocalCache$Segment.get(LocalCache.java:2044)
	at com.datastax.oss.driver.shaded.guava.common.cache.LocalCache.get(LocalCache.java:3951)
	at com.datastax.oss.driver.shaded.guava.common.cache.LocalCache.getOrLoad(LocalCache.java:3973)
	at com.datastax.oss.driver.shaded.guava.common.cache.LocalCache$LocalLoadingCache.get(LocalCache.java:4957)
	at com.datastax.oss.driver.shaded.guava.common.cache.LocalCache$LocalLoadingCache.getUnchecked(LocalCache.java:4963)
	""",

    """2026-03-14 15:45:13 ERROR [http-nio-8080-exec-171] UserServiceImpl:5990 This Symbol does have Near Month LTP FUT:PIDILITIND 30 Mar 2026dc - This Symbol does have Near Month LTP FUT:PIDILITIND 30 Mar 2026
com.definedge.core.common.ApplicationException: Codec not found for requested operation: [INT <-> java.lang.String]
	at com.definedge.core.server.DataAnalysisBean.getLtp(DataAnalysisBean.java:15819)
	at com.definedge.servlet.UserServiceImpl.getLtp(UserServiceImpl.java:5988)
	at jdk.internal.reflect.GeneratedMethodAccessor382.invoke(Unknown Source)
	at java.base/jdk.internal.reflect.DelegatingMethodAccessorImpl.invoke(Unknown Source)
	at java.base/java.lang.reflect.Method.invoke(Unknown Source)
	at com.google.gwt.user.server.rpc.RPC.invokeAndEncodeResponse(RPC.java:587)
	at com.google.gwt.user.server.rpc.RemoteServiceServlet.processCall(RemoteServiceServlet.java:333)
	at com.google.gwt.user.server.rpc.RemoteServiceServlet.processCall(RemoteServiceServlet.java:303)
	at com.google.gwt.user.server.rpc.RemoteServiceServlet.processPost(RemoteServiceServlet.java:373)
	at com.google.gwt.user.server.rpc.AbstractRemoteServiceServlet.doPost(AbstractRemoteServiceServlet.java:62)
	at javax.servlet.http.HttpServlet.service(HttpServlet.java:555)
	at javax.servlet.http.HttpServlet.service(HttpServlet.java:623)
	at org.apache.catalina.core.ApplicationFilterChain.internalDoFilter(ApplicationFilterChain.java:209)
	at org.apache.catalina.core.ApplicationFilterChain.doFilter(ApplicationFilterChain.java:153)
	at org.apache.tomcat.websocket.server.WsFilter.doFilter(WsFilter.java:51)
	at org.apache.catalina.core.ApplicationFilterChain.internalDoFilter(ApplicationFilterChain.java:178)
	at org.apache.catalina.core.ApplicationFilterChain.doFilter(ApplicationFilterChain.java:153)
	at com.definedge.servlet.WebAccessFilter.doFilter(WebAccessFilter.java:83)
"""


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