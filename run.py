import argparse
import pandas as pd
import yaml
import json
import logging
import time
import numpy as np
import sys

def setup_logger(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

def main(args):
    start_time = time.time()

    try:
        setup_logger(args.log_file)
        logging.info("Started")

        with open(args.config) as f:
            config = yaml.safe_load(f)

        seed = config["seed"]
        window = config["window"]
        version = config["version"]

        np.random.seed(seed)

        df = pd.read_csv(args.input)

        if "close" not in df.columns:
            raise ValueError("Missing 'close' column")

        df["rolling_mean"] = df["close"].rolling(window).mean()
        df["signal"] = (df["close"] > df["rolling_mean"]).astype(int)

        result = {
            "version": version,
            "rows_processed": len(df),
            "metric": "signal_rate",
            "value": round(df["signal"].mean(), 4),
            "latency_ms": int((time.time() - start_time) * 1000),
            "seed": seed,
            "status": "success"
        }

        with open(args.output, "w") as f:
            json.dump(result, f, indent=4)

        logging.info("Success")

        print(json.dumps(result, indent=4))

    except Exception as e:
        error = {
            "version": "v1",
            "status": "error",
            "error_message": str(e)
        }

        with open(args.output, "w") as f:
            json.dump(error, f, indent=4)

        print(json.dumps(error, indent=4))
        sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)

    args = parser.parse_args()
    main(args)