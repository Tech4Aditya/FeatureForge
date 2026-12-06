#!/bin/bash
# Oracle: restore the reference implementation.
cd /app && patch -p1 --no-backup-if-mismatch < /solution/reference.patch
