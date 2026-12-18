-- Offline review only. The trusted host verifies both the journal and its projections.
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;
PRAGMA recursive_triggers=ON;
CREATE TABLE review_events (
 seq INTEGER PRIMARY KEY CHECK(seq>=0),
 kind TEXT NOT NULL CHECK(kind IN ('registry_pins','taxonomy_errors','ledger_errors','assumption_branches','record_revisions','promotion_evaluations')),
 prev TEXT NOT NULL CHECK(length(prev)=64),
 payload TEXT NOT NULL,
 head TEXT NOT NULL UNIQUE CHECK(length(head)=64),
 activation INTEGER NOT NULL DEFAULT 0 CHECK(activation=0)
) STRICT;
CREATE TABLE registry_pins (
 seq INTEGER PRIMARY KEY REFERENCES review_events(seq),
 context_hash TEXT UNIQUE NOT NULL CHECK(length(context_hash)=64 AND context_hash NOT GLOB '*[^0-9a-f]*'),
 original_hash TEXT NOT NULL CHECK(length(original_hash)=64 AND original_hash NOT GLOB '*[^0-9a-f]*'),
 registry_hash TEXT NOT NULL CHECK(length(registry_hash)=64 AND registry_hash NOT GLOB '*[^0-9a-f]*'),
 governance_hash TEXT NOT NULL CHECK(length(governance_hash)=64 AND governance_hash NOT GLOB '*[^0-9a-f]*'),
 rubric_hash TEXT NOT NULL CHECK(length(rubric_hash)=64 AND rubric_hash NOT GLOB '*[^0-9a-f]*'),
 activation INTEGER NOT NULL DEFAULT 0 CHECK(activation=0)
) STRICT;
CREATE TABLE taxonomy_errors (
 seq INTEGER PRIMARY KEY REFERENCES review_events(seq),
 input_hash TEXT NOT NULL CHECK(length(input_hash)=64 AND input_hash NOT GLOB '*[^0-9a-f]*'),
 code TEXT CHECK(code IN ('source','unknown','collision','vocabulary','historical')) NOT NULL,
 activation INTEGER NOT NULL DEFAULT 0 CHECK(activation=0)
) STRICT;
CREATE TABLE ledger_errors (
 seq INTEGER PRIMARY KEY REFERENCES review_events(seq),
 input_hash TEXT NOT NULL CHECK(length(input_hash)=64 AND input_hash NOT GLOB '*[^0-9a-f]*'),
 code TEXT CHECK(code IN ('schema','context','evidence','lineage','exposure','policy')) NOT NULL,
 activation INTEGER NOT NULL DEFAULT 0 CHECK(activation=0)
) STRICT;
CREATE TABLE assumption_branches (
 seq INTEGER PRIMARY KEY REFERENCES review_events(seq),
 branch_hash TEXT UNIQUE NOT NULL CHECK(length(branch_hash)=64 AND branch_hash NOT GLOB '*[^0-9a-f]*'),
 parent_hash TEXT NOT NULL CHECK(length(parent_hash)=64 AND parent_hash NOT GLOB '*[^0-9a-f]*'),
 kind TEXT CHECK(kind IN ('conditional_paper','foundation','sensitivity')) NOT NULL,
 activation INTEGER NOT NULL DEFAULT 0 CHECK(activation=0)
) STRICT;
CREATE TABLE record_revisions (
 seq INTEGER PRIMARY KEY REFERENCES review_events(seq),
 record_hash TEXT UNIQUE NOT NULL CHECK(length(record_hash)=64 AND record_hash NOT GLOB '*[^0-9a-f]*'),
 action TEXT CHECK(action IN ('ADD','CORRECT','SUPERSEDE','EXCLUDE')) NOT NULL,
 parents_hash TEXT NOT NULL CHECK(length(parents_hash)=64 AND parents_hash NOT GLOB '*[^0-9a-f]*'),
 activation INTEGER NOT NULL DEFAULT 0 CHECK(activation=0)
) STRICT;
CREATE TABLE promotion_evaluations (
 seq INTEGER PRIMARY KEY REFERENCES review_events(seq),
 study_hash TEXT UNIQUE NOT NULL CHECK(length(study_hash)=64 AND study_hash NOT GLOB '*[^0-9a-f]*'),
 sample_hash TEXT NOT NULL CHECK(length(sample_hash)=64 AND sample_hash NOT GLOB '*[^0-9a-f]*'),
 evaluation_hash TEXT NOT NULL CHECK(length(evaluation_hash)=64 AND evaluation_hash NOT GLOB '*[^0-9a-f]*'),
 synthetic INTEGER CHECK(synthetic IN (0,1)) NOT NULL,
 d1 INTEGER CHECK(d1 IN (0,1)) NOT NULL,
 d2 INTEGER CHECK(d2 IN (0,1)) NOT NULL,
 d3 INTEGER CHECK(d3 IN (0,1)) NOT NULL,
 d4 INTEGER CHECK(d4 IN (0,1)) NOT NULL,
 d5 INTEGER CHECK(d5 IN (0,1)) NOT NULL,
 controls_all_pass INTEGER CHECK(controls_all_pass IN (0,1)) NOT NULL,
 e7_clean INTEGER CHECK(e7_clean IN (0,1)) NOT NULL,
 reviewer_count INTEGER CHECK(reviewer_count BETWEEN 0 AND 10000) NOT NULL,
 closed INTEGER CHECK(closed=1) NOT NULL,
 protocol_clear INTEGER CHECK(protocol_clear IN (0,1)) NOT NULL,
 eligible_for_decision INTEGER GENERATED ALWAYS AS (closed AND synthetic=0 AND protocol_clear AND controls_all_pass AND e7_clean AND reviewer_count>=3 AND d1+d2+d3+d4+d5>=4) STORED,
 activation INTEGER NOT NULL DEFAULT 0 CHECK(activation=0)
) STRICT;
CREATE TRIGGER review_events_update BEFORE UPDATE ON review_events BEGIN SELECT RAISE(ABORT,'append only'); END;
CREATE TRIGGER review_events_delete BEFORE DELETE ON review_events BEGIN SELECT RAISE(ABORT,'append only'); END;
CREATE TRIGGER review_events_insert BEFORE INSERT ON review_events WHEN (EXISTS(SELECT 1 FROM review_events WHERE seq=NEW.seq)) OR (NEW.seq!=COALESCE((SELECT MAX(seq)+1 FROM review_events),0)) OR (NEW.seq>0 AND NEW.prev!=(SELECT head FROM review_events ORDER BY seq DESC LIMIT 1)) OR (EXISTS(SELECT 1 FROM review_events WHERE head=NEW.head)) OR ((NEW.seq=0)!=(NEW.kind='registry_pins')) BEGIN SELECT RAISE(ABORT,'bad link or duplicate'); END;
CREATE TRIGGER registry_pins_update BEFORE UPDATE ON registry_pins BEGIN SELECT RAISE(ABORT,'append only'); END;
CREATE TRIGGER registry_pins_delete BEFORE DELETE ON registry_pins BEGIN SELECT RAISE(ABORT,'append only'); END;
CREATE TRIGGER registry_pins_insert BEFORE INSERT ON registry_pins WHEN (EXISTS(SELECT 1 FROM registry_pins WHERE seq=NEW.seq)) OR (NOT EXISTS(SELECT 1 FROM review_events WHERE seq=NEW.seq AND kind='registry_pins')) OR (EXISTS(SELECT 1 FROM registry_pins WHERE context_hash=NEW.context_hash)) BEGIN SELECT RAISE(ABORT,'bad link or duplicate'); END;
CREATE TRIGGER taxonomy_errors_update BEFORE UPDATE ON taxonomy_errors BEGIN SELECT RAISE(ABORT,'append only'); END;
CREATE TRIGGER taxonomy_errors_delete BEFORE DELETE ON taxonomy_errors BEGIN SELECT RAISE(ABORT,'append only'); END;
CREATE TRIGGER taxonomy_errors_insert BEFORE INSERT ON taxonomy_errors WHEN (EXISTS(SELECT 1 FROM taxonomy_errors WHERE seq=NEW.seq)) OR (NOT EXISTS(SELECT 1 FROM review_events WHERE seq=NEW.seq AND kind='taxonomy_errors')) BEGIN SELECT RAISE(ABORT,'bad link or duplicate'); END;
CREATE TRIGGER ledger_errors_update BEFORE UPDATE ON ledger_errors BEGIN SELECT RAISE(ABORT,'append only'); END;
CREATE TRIGGER ledger_errors_delete BEFORE DELETE ON ledger_errors BEGIN SELECT RAISE(ABORT,'append only'); END;
CREATE TRIGGER ledger_errors_insert BEFORE INSERT ON ledger_errors WHEN (EXISTS(SELECT 1 FROM ledger_errors WHERE seq=NEW.seq)) OR (NOT EXISTS(SELECT 1 FROM review_events WHERE seq=NEW.seq AND kind='ledger_errors')) BEGIN SELECT RAISE(ABORT,'bad link or duplicate'); END;
CREATE TRIGGER assumption_branches_update BEFORE UPDATE ON assumption_branches BEGIN SELECT RAISE(ABORT,'append only'); END;
CREATE TRIGGER assumption_branches_delete BEFORE DELETE ON assumption_branches BEGIN SELECT RAISE(ABORT,'append only'); END;
CREATE TRIGGER assumption_branches_insert BEFORE INSERT ON assumption_branches WHEN (EXISTS(SELECT 1 FROM assumption_branches WHERE seq=NEW.seq)) OR (NOT EXISTS(SELECT 1 FROM review_events WHERE seq=NEW.seq AND kind='assumption_branches')) OR (EXISTS(SELECT 1 FROM assumption_branches WHERE branch_hash=NEW.branch_hash)) BEGIN SELECT RAISE(ABORT,'bad link or duplicate'); END;
CREATE TRIGGER record_revisions_update BEFORE UPDATE ON record_revisions BEGIN SELECT RAISE(ABORT,'append only'); END;
CREATE TRIGGER record_revisions_delete BEFORE DELETE ON record_revisions BEGIN SELECT RAISE(ABORT,'append only'); END;
CREATE TRIGGER record_revisions_insert BEFORE INSERT ON record_revisions WHEN (EXISTS(SELECT 1 FROM record_revisions WHERE seq=NEW.seq)) OR (NOT EXISTS(SELECT 1 FROM review_events WHERE seq=NEW.seq AND kind='record_revisions')) OR (EXISTS(SELECT 1 FROM record_revisions WHERE record_hash=NEW.record_hash)) BEGIN SELECT RAISE(ABORT,'bad link or duplicate'); END;
CREATE TRIGGER promotion_evaluations_update BEFORE UPDATE ON promotion_evaluations BEGIN SELECT RAISE(ABORT,'append only'); END;
CREATE TRIGGER promotion_evaluations_delete BEFORE DELETE ON promotion_evaluations BEGIN SELECT RAISE(ABORT,'append only'); END;
CREATE TRIGGER promotion_evaluations_insert BEFORE INSERT ON promotion_evaluations WHEN (EXISTS(SELECT 1 FROM promotion_evaluations WHERE seq=NEW.seq)) OR (NOT EXISTS(SELECT 1 FROM review_events WHERE seq=NEW.seq AND kind='promotion_evaluations')) OR (EXISTS(SELECT 1 FROM promotion_evaluations WHERE study_hash=NEW.study_hash)) BEGIN SELECT RAISE(ABORT,'bad link or duplicate'); END;
CREATE VIEW review_log AS
 SELECT e.seq,e.kind,e.head,e.activation,p.eligible_for_decision,p.synthetic,
        COALESCE(t.code,l.code) AS issue,r.action
 FROM review_events e
 LEFT JOIN taxonomy_errors t USING(seq) LEFT JOIN ledger_errors l USING(seq)
 LEFT JOIN record_revisions r USING(seq) LEFT JOIN promotion_evaluations p USING(seq);
