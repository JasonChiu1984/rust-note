-- 呼叫端持有 IMMEDIATE 交易。v1 只知道最後一次提交後的完整狀態。
CREATE TABLE commit_ends(
    seq INTEGER PRIMARY KEY REFERENCES ledger(seq) CHECK(seq>0),
    baseline INTEGER NOT NULL CHECK(baseline IN (0,1))
) STRICT;
INSERT INTO commit_ends(seq,baseline)
SELECT MAX(seq),1 FROM ledger HAVING COUNT(*)>0;
CREATE UNIQUE INDEX one_baseline ON commit_ends(baseline) WHERE baseline=1;
CREATE TRIGGER ends_no_update BEFORE UPDATE ON commit_ends
BEGIN SELECT RAISE(ABORT,'immutable boundary'); END;
CREATE TRIGGER ends_no_delete BEFORE DELETE ON commit_ends
BEGIN SELECT RAISE(ABORT,'immutable boundary'); END;
PRAGMA user_version=2;
