select
    * exclude (transaction_id, amount),
    cast(transaction_id as varchar) as transaction_id,
    cast(amount as decimal(38, 2)) as amount
from RAW_DB.RAW_SCHEMA.TRANSACTIONS