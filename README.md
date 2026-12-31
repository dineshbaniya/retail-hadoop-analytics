# Retail Big Data Analytics Using Hadoop and MapReduce

Batch analysis of 1,00,000 synthetic retail transactions from 200 stores.

## Tools
Hadoop 3.5.0 (Ubuntu on WSL 2), Java 17, Python 3, Pandas, Matplotlib

## Files
- `generate_dataset.py` – creates `retail_sales.csv`
- `mapper.py`, `reducer.py` – Hadoop Streaming MapReduce
- `dashboard.py` – charts and CSV reports
- `results.txt` – MapReduce output
- `reports/` – 5 charts and 5 CSV reports

## How to run
With HDFS running:

```bash
python3 generate_dataset.py
hdfs dfs -mkdir -p /retail/input
hdfs dfs -D dfs.blocksize=1048576 -put -f retail_sales.csv /retail/input/
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-3.5.0.jar \
  -D mapreduce.framework.name=local -D mapreduce.job.reduces=1 \
  -files mapper.py,reducer.py \
  -input /retail/input/retail_sales.csv -output /retail/output \
  -mapper "python3 mapper.py" -reducer "python3 reducer.py"
hdfs dfs -get -f /retail/output/part-00000 results.txt
python3 dashboard.py
```

The output folder `/retail/output` must not already exist.

## Results
- Total revenue: INR 2,49,77,08,920
- Highest revenue store: S155; lowest: S106
- Best-selling product: Headphones (15,485 units)

## Limitations
Single computer, local-mode MapReduce, random data.
