-- One row for each week, channel, category and country. Invented data.
CREATE TABLE sales (
  week     INTEGER NOT NULL,
  channel  TEXT    NOT NULL,
  category TEXT    NOT NULL,
  country  TEXT    NOT NULL,
  sessions INTEGER NOT NULL,
  orders   INTEGER NOT NULL,
  revenue  INTEGER NOT NULL,
  returned INTEGER NOT NULL, -- orders sent back
  spend    INTEGER NOT NULL, -- 0 when the channel has no ad cost
  PRIMARY KEY (week, channel, category, country)
);
