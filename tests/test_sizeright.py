import json, math, unittest
from sizeright.backtest import backtest, sma
from sizeright.coingecko import context, retry_after_wait, solana_markets
from sizeright.sample_data import sample_prices
from sizeright.server import render
from sizeright.sizing import cpmm_slippage_pct, size_position
from sizeright.solana import valid_mint

class Sizing(unittest.TestCase):
    def test_risk_math(self):
        r=size_position(10000,1,0.04,0.03,liquidity_usd=50000)
        self.assertAlmostEqual(r["notional_usd"],400); self.assertAlmostEqual(r["max_loss_usd"],100)
        self.assertEqual(r["binding_cap"],"risk")
    def test_liquidity_cap_binds(self):
        r=size_position(100000,2,1.0,0.5,liquidity_usd=10000)
        self.assertAlmostEqual(r["notional_usd"],100); self.assertEqual(r["binding_cap"],"liquidity")
        self.assertTrue(r["warnings"])
    def test_account_cap_binds(self):
        r=size_position(1000,50,1.0,0.9)
        self.assertAlmostEqual(r["notional_usd"],100); self.assertEqual(r["binding_cap"],"account")
    def test_invalid(self):
        for args in [(0,1,1,0.5),(1000,0,1,0.5),(1000,1,1,1),(1000,1,1,2),(1000,101,1,0.5),
                     (1000,1,float("nan"),0.5),(1000,1,float("inf"),0.5),(True,1,1,0.5)]:
            with self.assertRaises(ValueError): size_position(*args)
    def test_slippage_monotonic_and_capped(self):
        self.assertLess(cpmm_slippage_pct(100,100000),cpmm_slippage_pct(10000,100000))
        self.assertLessEqual(cpmm_slippage_pct(10**9,1000),100)
    def test_ladder(self):
        r=size_position(10000,1,2,1)
        self.assertEqual([x["multiple"] for x in r["take_profit_ladder"]],[2.0,5.0,10.0])
        self.assertAlmostEqual(sum(x["sell_fraction_of_original"] for x in r["take_profit_ladder"]),1.0)
class Backtest(unittest.TestCase):
    def test_sma(self): self.assertEqual(sma([1,2,3,4],2),[None,1.5,2.5,3.5])
    def test_no_lookahead_first_fill_after_signal(self):
        px=[100]*25+[110,120,130,140,150,160,170,180,190,200]
        r=backtest(px,fast=2,slow=5,fee_bps=0,slippage_bps=0)
        buys=[t for t in r["trades"] if t["side"]=="buy"]
        self.assertTrue(buys); self.assertGreaterEqual(buys[0]["bar"],26)
    def test_fees_reduce_equity(self):
        px=sample_prices()
        free=backtest(px,fee_bps=0,slippage_bps=0); costly=backtest(px,fee_bps=100,slippage_bps=100)
        self.assertGreater(free["final_equity"],costly["final_equity"])
    def test_deterministic(self):
        self.assertEqual(backtest(sample_prices()),backtest(sample_prices()))
    def test_invalid(self):
        for px in ([1]*5,[100]*9+[float("nan")],[100]*9+[0]):
            with self.assertRaises(ValueError): backtest(px)
        with self.assertRaises(ValueError): backtest(sample_prices(),fast=20,slow=5)
    def test_metrics_sane(self):
        r=backtest(sample_prices())
        self.assertTrue(math.isfinite(r["final_equity"])); self.assertGreaterEqual(r["max_drawdown_pct"],0)
        json.dumps(r,allow_nan=False)
class Misc(unittest.TestCase):
    def test_retry_after(self):
        self.assertEqual(retry_after_wait("-5"),0); self.assertEqual(retry_after_wait("999"),20)
        self.assertEqual(retry_after_wait("nan"),5); self.assertEqual(retry_after_wait("abc"),5)
    def test_sample_labeled_offline(self):
        self.assertEqual(context(sample=True)["source"],"sample")
        self.assertIn("SAMPLE",solana_markets(sample=True)["banner"])
    def test_valid_mint(self):
        self.assertTrue(valid_mint("So11111111111111111111111111111111111111112"))
        self.assertFalse(valid_mint("not a mint!")); self.assertFalse(valid_mint(None))
    def test_dashboard_escaped_and_attributed(self):
        h=render(sample=True)
        self.assertIn("Data by CoinGecko",h); self.assertIn("SAMPLE",h); self.assertIn('scope="col"',h)
if __name__=="__main__": unittest.main()
