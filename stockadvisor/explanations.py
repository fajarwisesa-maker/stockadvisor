"""Plain-language explanation of a recommendation."""

import config


def explain(result):
    """Turn a recommendation result into short, verifiable sentences.

    The function is deliberately tolerant of incomplete result dictionaries so
    the UI can still show a useful fallback instead of crashing.
    """
    try:
        evidence = result["evidence"]
        bayes = result["bayes"]
        row = result["recommended_row"]
        quantity = result["recommended_q"]

        median_sales = float(evidence["baseline_median"])
        latest = evidence["latest"]
        ratio = evidence.get("ratio")
        posterior = float(bayes["posterior"])
        position = row[config.COL_POSITION]
        shortage = float(row[config.COL_SHORTAGE])
        excess = float(row[config.COL_EXCESS])
        cost = float(row[config.COL_COST])
        budget = float(result.get("budget", 0))

        if ratio is None:
            comparison = (
                f"Penjualan minggu lalu ({latest}) dibandingkan dengan "
                "baseline tanpa penjualan."
            )
        else:
            change_percent = (float(ratio) - 1) * 100
            comparison = (
                f"Minggu lalu terjual {latest} unit, "
                f"{abs(change_percent):.0f}% "
                f"{'di atas' if change_percent >= 0 else 'di bawah'} "
                f"penjualan biasanya ({median_sales:g}); buktinya "
                f"{evidence['class']}."
            )

        sentences = [
            comparison,
            f"Peluang permintaan tinggi minggu depan adalah {posterior:.0%}.",
            (
                f"Rekomendasi: beli {quantity} unit, sehingga stok menjadi "
                f"{position:g}; perkiraan kekurangan {shortage:.1f} unit dan "
                f"sisa {excess:.1f} unit."
            ),
            (
                f"Biaya pembelian Rp{cost:,.0f} dari anggaran "
                f"Rp{budget:,.0f}."
            ),
        ]

        if any("budget" in str(warning).lower()
               for warning in result.get("warnings", [])):
            sentences.append(
                "Budget membatasi jumlah pembelian yang bisa dipilih."
            )

        return sentences[:5]
    except (KeyError, TypeError, ValueError, OverflowError):
        return ["Penjelasan belum tersedia untuk hasil ini."]
