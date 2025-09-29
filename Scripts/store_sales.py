import glob

import pyspark
from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, IntegerType, StringType, DoubleType
import os

# Start Spark session
# spark = SparkSession.builder.config(conf=conf).getOrCreate()
spark = SparkSession.builder.remote("sc://localhost:15002").getOrCreate()
print("Spark Session Started")

# sales_df.writeTo("nessie.sales.sales_data_raw").createOrReplace()

spark.sql("CREATE NAMESPACE IF NOT EXISTS nessie.tpcds;").show()

append = False
old_dir = "x"
for filename in glob.iglob('tpcds_10/**', recursive=True):
    if os.path.isfile(filename): # filter dirs
        if "parquet" in filename and "web_sales" in filename:
            dirname = filename.split("\\")[1]
            filename = filename.split("\\")[2]
            df = spark.read.parquet(
                f"C:\\_Daten\\Python\\pyspark1\\tpcds_10\\{dirname}\\{filename}",
                header=True, inferSchema=True)
            print(filename, dirname, df.count(), "rows loaded")
            if "web_sales" in dirname:

                n_splits = 8
                each_len = df.count() // n_splits
                copy_df = df

                i = 0
                first_insert = True
                while i < n_splits:
                    # Get the top `each_len` number of rows
                    temp_df = copy_df.limit(each_len)

                    # Truncate the `copy_df` to remove
                    # the contents fetched for `temp_df`
                    copy_df = copy_df.subtract(temp_df)

                    if first_insert:
                        print("first", temp_df.count())
                        temp_df.writeTo(f"nessie.tpcds.{dirname}").createOrReplace()
                        first_insert = False

                    else:
                        print(temp_df.count())
                        temp_df.writeTo(f"nessie.tpcds.{dirname}").append()
                        print(temp_df.count())

                    # Increment the split number
                    i += 1


                # for df_split in splits:
                #     print(filename, dirname, df_split.count(), "rows loaded")
                #     if first_insert:
                #         df_split.writeTo(f"nessie.tpcds.{dirname}").createOrReplace()
                #         first_insert = False
                #     else:
                #         df_split.writeTo(f"nessie.tpcds.{dirname}").append()
            else:
                if old_dir != dirname:
                    df.writeTo(f"nessie.tpcds.{dirname}").createOrReplace()
                    old_dir = dirname
                else:
                    df.writeTo(f"nessie.tpcds.{dirname}").append()

spark.stop()