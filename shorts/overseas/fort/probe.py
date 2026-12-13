import sys
import multiprocessing as mp
from film import test

if __name__ == "__main__":
    with mp.Pool(4) as pool:
        test([int(f) for f in sys.argv[1:]], pool)
