# Setup a local Spark server

This test is done using Python 3.11 and Spark 3.5.6. Please be aware, that Python 3.12 and later is not supported.

So first download the Pre-built for Apache Hadoop 3.3  spark-3.5.6-bin-hadoop3.tgz from spark.apache.org
 and extract the archive to c:\spark. As we are running in Windows, we will also need the hadoop winutils, 
which can be downloaded e.g. here:  https://github.com/cdarlint/winutils. Afterwards copy the bin folder from version 3.3.6 to
c:\spark\hadoop\bin

Now we need to add some environment variables in windows: 

SPARK_HOME = C:\spark\spark-3.5.6-bin-hadoop3
<br>HADOOP_HOME = C:\spark\hadoop
<br>AWS_PACKAGES = ("bundle" "url-connection-client" )
<br>AWS_REGION = us-east-1
<br>AWS_SDK_VERSION 2.17.230
<br>MINIO_REGION = us-east-1

and finally add the following directories to PATH:
%SPARK_HOME%\bin
<br>%HADOOP_HOME%\bin

Now we need to download some jars and simply copy then to our SPARK_HOME/jars directory:
<br>iceberg-spark-runtime-3.5_2.12-1.9.2.jar
<br>bundle-2.33.3.jar
<br>postgresql-42.7.7.jar
<br>url-connection-client-2.33.3.jar
<br>nessie-spark-extensions-3.5_2.12-0.105.0.jar

as a last step we will put our configuration in spark-defaults.conf and store it in SPARK_HOME/conf:

I am using the IP address directly in the config, as I had some troubles using localhost. Please adjust to your IP address 

```
spark.master                                    spark://192.168.1.81:7077
spark.eventLog.enabled                          false
									          
spark.jars.packages                             org.postgresql:postgresql:42.7.3,org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.9.2,org.projectnessie.nessie-integrations:nessie-spark-extensions-3.5_2.12:0.105.0,software.amazon.awssdk:bundle:2.33.3,software.amazon.awssdk:url-connection-client:2.33.3,org.apache.spark:spark-connect_2.12:3.5.4
																								
spark.sql.extensions                            org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions,org.projectnessie.spark.extensions.NessieSparkSessionExtensions
									          
spark.sql.defaultCatalog                        nessie
spark.sql.catalog.nessie                        org.apache.iceberg.spark.SparkCatalog
spark.sql.catalog.nessie.uri                    http://192.168.1.81:30021/api/v2
spark.sql.catalog.nessie.ref                    main
spark.sql.catalog.nessie.authentication.type    NONE
spark.sql.catalog.nessie.catalog-impl           org.apache.iceberg.nessie.NessieCatalog
spark.sql.catalog.nessie.s3.endpoint            http://192.168.1.81:30000
spark.sql.catalog.nessie.warehouse              s3://nessie-warehouse
spark.sql.catalog.nessie.io-impl                org.apache.iceberg.aws.s3.S3FileIO
```

now we can start the spark master: 
to be able to follow the logs, I start every command in an own cmd or powershell window

```spark-class org.apache.spark.deploy.master.Master --host 192.168.1.81```

and spark worker: 

```spark-class org.apache.spark.deploy.worker.Worker spark://192.168.1.81:7077 -c 4 -m 4G```

here I limited to 4 cores and 4 GB of memory. Without limit I sometimes ran in a not sufficient resources error.
(which also popped up sometime after the PC has been suspended before)

now let's also start the spark connect server:

```spark-submit --class org.apache.spark.sql.connect.service.SparkConnectServer 1 --name "Spark Connect server"```

which is needed for a connection from pyspark. 

finally we are also starting the Thrift server, which is needed for connections via JDBC, e.g. from dBeaver

```spark-submit --class org.apache.spark.sql.hive.thriftserver.HiveThriftServer2 spark-internal```

You can check the status of the Spark server here: http://localhost:8080  


now we can run our first tests in Pyspark :-) 
<br>
please bear in mind, that python version need to be 3.11 max !

```
import pyspark
from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, IntegerType, StringType, DoubleType
import os

spark = SparkSession.builder.remote("sc://localhost:15002").getOrCreate()
print("Spark Session Started")

# Define a schema for the sales data
schema = StructType([
    StructField("order_id", IntegerType(), True),
    StructField("customer_id", IntegerType(), True),
    StructField("product", StringType(), True),
    StructField("quantity", IntegerType(), True),
    StructField("price", DoubleType(), True),
    StructField("order_date", StringType(), True)
])

# Create a DataFrame with messy sales data (including duplicates and errors)
sales_data = [
    (1, 101, "Laptop", 1, 1000.00, "2023-08-01"),
    (2, 102, "Mouse", 2, 25.50, "2023-08-01"),
    (3, 103, "Keyboard", 1, 45.00, "2023-08-01"),
    (1, 101, "Laptop", 1, 1000.00, "2023-08-01"),  # Duplicate
    (4, 104, "Monitor", None, 200.00, "2023-08-02"),  # Missing quantity
    (5, None, "Mouse", 1, 25.50, "2023-08-02")  # Missing customer_id
]

# Convert the data into a DataFrame
sales_df = spark.createDataFrame(sales_data, schema)

# Create the "sales" namespace
spark.sql("CREATE NAMESPACE if not exists nessie.sales;").show()

# Write the DataFrame to an Iceberg table in the Nessie catalog
sales_df.writeTo("nessie.sales.sales_data_raw3").createOrReplace()

# Verify by reading from the Iceberg table
spark.read.table("nessie.sales.sales_data_raw3").show()

print(spark.sql("show catalogs").show())

print(spark.sql("show namespaces").show())

# Stop the Spark session
print("Now stopping Spark session ")
spark.stop()
print("End of spark session")
```






