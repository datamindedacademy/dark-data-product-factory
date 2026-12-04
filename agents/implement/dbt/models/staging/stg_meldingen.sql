select melding_id, gemeld_op::date as gemeld_op, categorie, CD_SECTOR as cd_sector, status,
       try_cast(opgelost_op as date) as opgelost_op, kanaal
from read_csv('data/meldingen.csv', all_varchar=true)
