
        - containerPort: 8080       # Master Web UI
        - containerPort: 7077       # Master Port for job submissions
        - containerPort: 8081       # Worker Web UI
        - containerPort: 4040       # Additional Spark job UI ports for more jobs
        - containerPort: 4041
        - containerPort: 4042
        - containerPort: 4043
        - containerPort: 4044
        - containerPort: 4045
        - containerPort: 18080      # Spark History Server
        - containerPort: 8888       # Jupyter Notebook
        - containerPort: 10000      # Thrift Server  JDBC Connect, e.g. dBeaver
        - containerPort: 15002      # Spark connect

<br>http://localhost:30050    8080 Master Web UI
<br>http://localhost:30051    7077 Master port for job submissions
<br>http://localhost:30052    8081 Worker Web UI
<br>http://localhost:30060    4040 Additional Spark job UI ports for more jobs
<br>http://localhost:30061    4041 
<br>http://localhost:30062    4042
<br>http://localhost:30063    4043
<br>http://localhost:30064    4044
<br>http://localhost:30065    4045
<br>http://localhost:30053    18080 Spark History Server
<br>http://localhost:30054    8888  Jupyter Notebook
<br>http://localhost:30070    10000 Thrift Server
<br>http://localhost:30071    15002 Connect Server
