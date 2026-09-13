# Checksum portability correction (2026-09-13)

The repository's `.gitattributes` stores text with LF newlines. Two entries in
the original release checksum manifest instead described local CRLF copies:
`data/boundary_cycle_n18432.json` and `results/interval_certificate.json`.
The root `SHA256SUMS` now describes the exact Git-stored bytes. Neither of
these historical data files was changed. The previous manifest is preserved
as [SHA256SUMS.original](SHA256SUMS.original).

Likewise, `regular-stars/current-constructions.json` hashes UTF-8 candidate
text with LF newlines. Its exporter and regression tests normalize newlines
before hashing, so the hashes agree with Git and are independent of whether
the local research copy uses LF or CRLF. Numerical data is unaffected.

历史校验清单中两个 JSON 文件的哈希对应本地 CRLF 换行版本，而 Git 存储的是 LF
版本。本次仅修正根目录清单中的这两个哈希，历史数据文件未改动，旧清单保留在
`SHA256SUMS.original`。当前候选索引也统一按 UTF-8、LF 换行计算哈希；所有数值
结果不变。
