SELECT pl_name, hostname, pl_controv_flag,
       pl_rade, pl_radeerr1, pl_radeerr2, pl_radelim, pl_rade_reflink,
       pl_bmasse, pl_bmasseerr1, pl_bmasseerr2, pl_bmasselim,
       pl_bmassprov, pl_bmasse_reflink,
       pl_eqt, pl_eqterr1, pl_eqterr2, pl_eqtlim, pl_eqt_reflink,
       pl_insol, pl_insolerr1, pl_insolerr2, pl_insollim, pl_insol_reflink,
       st_spectype, st_teff
FROM pscomppars
ORDER BY pl_name
