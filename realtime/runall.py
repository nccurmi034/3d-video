import sys
from drive import run
a,b=int(sys.argv[2]),int(sys.argv[3])
run(range(a,b),sys.argv[1],quiet=True)
