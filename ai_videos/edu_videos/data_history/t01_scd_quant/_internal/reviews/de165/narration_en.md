---
worker_id: de_narrator_en
stage: 3
role: creator
status: complete
---

- l01: {SCD1|S C D one} and {SCD2|S C D two} handle changes to dimension attributes differently. {SCD1|S C D one} overwrites the old value. {SCD2|S C D two} keeps separate versions with effective dates, so you can identify which description applied at a given time.
- l02: SCD stands for Slowly Changing Dimension. A stock's sector is one example of a dimension attribute that can change. We'll use simulated quant trading data to show how these updates work.
- l05: The trade fact table stores dates and profit or loss. The stock dimension table stores stock identifiers and descriptions such as sector. We'll keep the trades unchanged and compare how updating the dimension affects their joins.
- l24: For any dimension attribute, ask whether you need only the latest value or also its history. Choose {SCD1|S C D one} or {SCD2|S C D two} to meet those query needs. {SCD2|S C D two} can provide current as well as historical versions.
