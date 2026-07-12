with source as (
    select
        * exclude (transaction_id, amount),
        cast(transaction_id as varchar) as transaction_id,
        cast(amount as decimal(38, 2)) as amount
    from RAW_DB.RAW_SCHEMA.TRANSACTIONS
)
select *
from source
where transaction_id is not null
  and amount > 0