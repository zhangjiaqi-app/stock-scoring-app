"""
价值投资选股评分系统
基于本杰明·格雷厄姆价值投资理念
"""

import pandas as pd
import numpy as np
import os
import sys
from typing import Dict, List, Optional


class ValueInvestmentScorer:
    """价值投资评分系统"""

    # 中英文列名映射
    COLUMN_MAPPING = {
        "公司名称": "company_name",
        "当前股价": "stock_price",
        "市值": "market_cap",
        "总股本": "total_shares",
        "市盈率(P/E)": "pe_ratio",
        "市净率(P/B)": "pb_ratio",
        "息税前利润(EBIT)": "ebit",
        "净利润": "net_income",
        "投入资本": "invested_capital",
        "税率": "tax_rate",
        "总债务": "total_debt",
        "总负债": "total_liabilities",
        "利息费用": "interest_expense",
        "流动资产": "current_assets",
        "流动负债": "current_liabilities",
        "现金及现金等价物": "cash_equivalents",
        "短期投资": "short_term_investments",
        "经营现金流": "operating_cash_flow",
        "总资产": "total_assets",
    }

    def __init__(self):
        self.score_rules = {
            "pe_ratio": {"name": "适度的市盈率", "score": 10},
            "pb_ratio": {"name": "合理的市净率", "score": 10},
            "roic": {"name": "盈利稳定性(ROIC)", "score": 5},
            "debt_nca": {"name": "适度的负债水平", "score": 10},
            "debt_ratio": {"name": "更严格的负债水平", "score": 10},
            "current_ratio": {"name": "充足的流动性", "score": 10},
            "buy_price": {"name": "买入价格条件(NCAV)", "score": 15},
            "cash_vs_market": {"name": "理想情况(现金>市值)", "score": 20},
            "interest_coverage": {"name": "利息保障倍数", "score": 5},
            "free_cash_flow": {"name": "自由现金流", "score": 5},
        }

    def normalize_column_names(self, df: pd.DataFrame) -> pd.DataFrame:
        """将中文列名映射为英文键名"""
        df_copy = df.copy()
        df_copy.columns = [self.COLUMN_MAPPING.get(col, col) for col in df_copy.columns]
        return df_copy

    def load_data_from_csv(self, filepath: str) -> pd.DataFrame:
        """从CSV文件加载股票数据并标准化列名"""
        df = pd.read_csv(filepath)
        return self.normalize_column_names(df)

    def load_data_from_dict(self, data: List[Dict]) -> pd.DataFrame:
        """从字典列表加载股票数据"""
        return pd.DataFrame(data)

    def calculate_pe_score(self, stock: Dict) -> tuple:
        """
        计算市盈率得分
        P/E = 股价 / EPS ≤ 15
        """
        try:
            pe_ratio = stock['pe_ratio']
            if pd.isna(pe_ratio):
                return 0, False, "数据缺失"
            pe_ratio = float(pe_ratio)
            if pe_ratio <= 15:
                score = 10
                passed = True
                detail = f"P/E = {pe_ratio:.2f} (≤15)"
            else:
                score = 0
                passed = False
                detail = f"P/E = {pe_ratio:.2f} (>15)"
            return score, passed, detail
        except (KeyError, TypeError, ZeroDivisionError, ValueError):
            return 0, False, "数据缺失"

    def calculate_pb_score(self, stock: Dict) -> tuple:
        """
        计算市净率得分
        若 P/B ≤ 1.5 则达标；否则需满足 P/E × P/B ≤ 22.5
        """
        try:
            pb_ratio = stock['pb_ratio']
            pe_ratio = stock['pe_ratio']

            if pd.isna(pb_ratio) or pd.isna(pe_ratio):
                return 0, False, "数据缺失"

            pb_ratio = float(pb_ratio)
            pe_ratio = float(pe_ratio)

            if pb_ratio <= 1.5:
                score = 10
                passed = True
                detail = f"P/B = {pb_ratio:.2f} (≤1.5)"
            elif pe_ratio * pb_ratio <= 22.5:
                score = 10
                passed = True
                detail = f"P/B = {pb_ratio:.2f}, P/E×P/B = {pe_ratio * pb_ratio:.2f} (≤22.5)"
            else:
                score = 0
                passed = False
                detail = f"P/B = {pb_ratio:.2f}, P/E×P/B = {pe_ratio * pb_ratio:.2f} (>22.5)"

            return score, passed, detail
        except (KeyError, TypeError, ZeroDivisionError, ValueError):
            return 0, False, "数据缺失"

    def calculate_roic_score(self, stock: Dict) -> tuple:
        """
        计算ROIC得分
        ROIC = NOPAT / 投入资本 > 10%
        NOPAT = EBIT × (1 - 税率)
        """
        try:
            ebit = stock.get('ebit')
            tax_rate = stock.get('tax_rate', 0.25)
            invested_capital = stock.get('invested_capital')

            if pd.isna(ebit) or pd.isna(invested_capital):
                return 0, False, "数据缺失"

            ebit = float(ebit)
            invested_capital = float(invested_capital)
            tax_rate = float(tax_rate) if not pd.isna(tax_rate) else 0.25

            if invested_capital <= 0:
                return 0, False, "投入资本为0或负数"

            nopat = ebit * (1 - tax_rate)
            roic = nopat / invested_capital * 100  # 转换为百分比

            if roic > 10:
                score = 5
                passed = True
                detail = f"ROIC = {roic:.2f}% (>10%)"
            else:
                score = 0
                passed = False
                detail = f"ROIC = {roic:.2f}% (≤10%)"

            return score, passed, detail
        except (KeyError, TypeError, ZeroDivisionError, ValueError):
            return 0, False, "数据缺失"

    def calculate_debt_nca_score(self, stock: Dict) -> tuple:
        """
        计算负债水平得分
        总债务 ≤ 净流动资产 (流动资产 - 流动负债)
        """
        try:
            total_debt = stock.get('total_debt')
            current_assets = stock.get('current_assets')
            current_liabilities = stock.get('current_liabilities')

            if any(pd.isna(v) for v in [total_debt, current_assets, current_liabilities]):
                return 0, False, "数据缺失"

            total_debt = float(total_debt)
            current_assets = float(current_assets)
            current_liabilities = float(current_liabilities)

            net_current_assets = current_assets - current_liabilities

            if total_debt <= net_current_assets:
                score = 10
                passed = True
                detail = f"总债务={total_debt:.0f}M ≤ 净流动资产={net_current_assets:.0f}M"
            else:
                score = 0
                passed = False
                detail = f"总债务={total_debt:.0f}M > 净流动资产={net_current_assets:.0f}M"

            return score, passed, detail
        except (KeyError, TypeError, ValueError):
            return 0, False, "数据缺失"

    def calculate_debt_ratio_score(self, stock: Dict) -> tuple:
        """
        计算资产负债率得分
        资产负债率 ≤ 50%
        """
        try:
            total_liabilities = stock.get('total_liabilities')
            total_assets = stock.get('total_assets')

            if any(pd.isna(v) for v in [total_liabilities, total_assets]):
                return 0, False, "数据缺失"

            total_liabilities = float(total_liabilities)
            total_assets = float(total_assets)

            if total_assets <= 0:
                return 0, False, "总资产为0或负数"

            debt_ratio = total_liabilities / total_assets * 100

            if debt_ratio <= 50:
                score = 10
                passed = True
                detail = f"资产负债率 = {debt_ratio:.2f}% (≤50%)"
            else:
                score = 0
                passed = False
                detail = f"资产负债率 = {debt_ratio:.2f}% (>50%)"

            return score, passed, detail
        except (KeyError, TypeError, ZeroDivisionError, ValueError):
            return 0, False, "数据缺失"

    def calculate_current_ratio_score(self, stock: Dict) -> tuple:
        """
        计算流动比率得分
        流动比率 = 流动资产 / 流动负债 ≥ 2.0
        """
        try:
            current_assets = stock.get('current_assets')
            current_liabilities = stock.get('current_liabilities')

            if any(pd.isna(v) for v in [current_assets, current_liabilities]):
                return 0, False, "数据缺失"

            current_assets = float(current_assets)
            current_liabilities = float(current_liabilities)

            if current_liabilities <= 0:
                return 0, False, "流动负债为0或负数"

            current_ratio = current_assets / current_liabilities

            if current_ratio >= 2.0:
                score = 10
                passed = True
                detail = f"流动比率 = {current_ratio:.2f} (≥2.0)"
            else:
                score = 0
                passed = False
                detail = f"流动比率 = {current_ratio:.2f} (<2.0)"

            return score, passed, detail
        except (KeyError, TypeError, ZeroDivisionError, ValueError):
            return 0, False, "数据缺失"

    def calculate_buy_price_score(self, stock: Dict) -> tuple:
        """
        计算买入价格条件得分
        股价 ≤ (2/3) × (NCAV / 总股本)
        NCAV = 流动资产 - 总负债
        """
        try:
            stock_price = stock.get('stock_price')
            current_assets = stock.get('current_assets')
            total_liabilities = stock.get('total_liabilities')
            total_shares = stock.get('total_shares')

            if any(pd.isna(v) for v in [stock_price, current_assets, total_liabilities, total_shares]):
                return 0, False, "数据缺失"

            stock_price = float(stock_price)
            current_assets = float(current_assets)
            total_liabilities = float(total_liabilities)
            total_shares = float(total_shares)

            if total_shares <= 0:
                return 0, False, "总股本为0或负数"

            ncav = current_assets - total_liabilities
            target_price = (2/3) * (ncav / total_shares)

            if stock_price <= target_price:
                score = 15
                passed = True
                detail = f"股价={stock_price:.2f} ≤ 目标价={target_price:.2f}"
            else:
                score = 0
                passed = False
                detail = f"股价={stock_price:.2f} > 目标价={target_price:.2f}"

            return score, passed, detail
        except (KeyError, TypeError, ZeroDivisionError, ValueError):
            return 0, False, "数据缺失"

    def calculate_cash_vs_market_score(self, stock: Dict) -> tuple:
        """
        计算理想情况得分
        公司现金 + 短期投资 > 市值
        """
        try:
            cash_equivalents = stock.get('cash_equivalents')
            short_term_investments = stock.get('short_term_investments')
            market_cap = stock.get('market_cap')

            if any(pd.isna(v) for v in [cash_equivalents, short_term_investments, market_cap]):
                return 0, False, "数据缺失"

            cash_equivalents = float(cash_equivalents)
            short_term_investments = float(short_term_investments)
            market_cap = float(market_cap)

            total_liquid = cash_equivalents + short_term_investments

            if total_liquid > market_cap:
                score = 20
                passed = True
                detail = f"现金+短投={total_liquid:.0f}M > 市值={market_cap:.0f}M (理想!)"
            else:
                score = 0
                passed = False
                detail = f"现金+短投={total_liquid:.0f}M ≤ 市值={market_cap:.0f}M"

            return score, passed, detail
        except (KeyError, TypeError, ValueError):
            return 0, False, "数据缺失"

    def calculate_interest_coverage_score(self, stock: Dict) -> tuple:
        """
        计算利息保障倍数得分
        EBIT / 利息费用 ≥ 3倍
        """
        try:
            ebit = stock.get('ebit')
            interest_expense = stock.get('interest_expense')

            if pd.isna(ebit):
                return 0, False, "数据缺失"
            ebit = float(ebit)

            if pd.isna(interest_expense) or interest_expense is None:
                return 5, True, "无利息费用"
            interest_expense = float(interest_expense)

            if interest_expense <= 0:
                return 5, True, "无利息费用或为负数"

            interest_coverage = ebit / interest_expense

            if interest_coverage >= 3:
                score = 5
                passed = True
                detail = f"利息保障倍数 = {interest_coverage:.2f} (≥3)"
            else:
                score = 0
                passed = False
                detail = f"利息保障倍数 = {interest_coverage:.2f} (<3)"

            return score, passed, detail
        except (KeyError, TypeError, ZeroDivisionError, ValueError):
            return 0, False, "数据缺失"

    def calculate_free_cash_flow_score(self, stock: Dict) -> tuple:
        """
        计算自由现金流得分
        经营现金流 > 净利润
        """
        try:
            operating_cash_flow = stock.get('operating_cash_flow')
            net_income = stock.get('net_income')

            if any(pd.isna(v) for v in [operating_cash_flow, net_income]):
                return 0, False, "数据缺失"

            operating_cash_flow = float(operating_cash_flow)
            net_income = float(net_income)

            if operating_cash_flow > net_income:
                score = 5
                passed = True
                detail = f"经营现金流={operating_cash_flow:.0f}M > 净利润={net_income:.0f}M"
            else:
                score = 0
                passed = False
                detail = f"经营现金流={operating_cash_flow:.0f}M ≤ 净利润={net_income:.0f}M"

            return score, passed, detail
        except (KeyError, TypeError, ValueError):
            return 0, False, "数据缺失"

    def calculate_score(self, stock: Dict) -> Dict:
        """
        计算单只股票的总分和各项得分
        """
        results = {
            "stock_code": stock.get('stock_code', 'N/A'),
            "stock_name": stock.get('company_name', stock.get('stock_name', 'N/A')),
            "scores": {},
            "total_score": 0,
            "max_score": 100,
            "is_ideal": False
        }

        # 逐项计算得分
        scoring_functions = [
            ("pe_ratio", self.calculate_pe_score),
            ("pb_ratio", self.calculate_pb_score),
            ("roic", self.calculate_roic_score),
            ("debt_nca", self.calculate_debt_nca_score),
            ("debt_ratio", self.calculate_debt_ratio_score),
            ("current_ratio", self.calculate_current_ratio_score),
            ("buy_price", self.calculate_buy_price_score),
            ("cash_vs_market", self.calculate_cash_vs_market_score),
            ("interest_coverage", self.calculate_interest_coverage_score),
            ("free_cash_flow", self.calculate_free_cash_flow_score),
        ]

        for key, func in scoring_functions:
            score, passed, detail = func(stock)
            results["scores"][key] = {
                "name": self.score_rules[key]["name"],
                "score": score,
                "max_score": self.score_rules[key]["score"],
                "passed": passed,
                "detail": detail
            }
            results["total_score"] += score

        # 判断是否满足"理想情况"
        results["is_ideal"] = results["scores"]["cash_vs_market"]["passed"]

        return results

    def calculate_all_stocks(self, df: pd.DataFrame) -> List[Dict]:
        """
        计算所有股票的得分
        """
        results = []
        for _, row in df.iterrows():
            stock_data = row.to_dict()
            result = self.calculate_score(stock_data)
            results.append(result)
        return results

    def get_investment_advice(self, total_score: int) -> str:
        """
        根据总分给出投资建议
        """
        if total_score >= 80:
            return "强烈建议关注（接近格雷厄姆理想股）"
        elif total_score >= 60:
            return "具备一定安全边际，可进一步研究"
        else:
            return "不符合格雷厄姆价值投资标准，谨慎投资"

    def print_results(self, results: List[Dict]):
        """
        打印评分结果
        """
        print("=" * 80)
        print("价值投资选股评分结果")
        print("基于本杰明·格雷厄姆价值投资理念")
        print("=" * 80)

        for result in results:
            print(f"\n{'=' * 80}")
            stock_name = result['stock_name']
            stock_code = result['stock_code']
            print(f"股票代码: {stock_code}")
            print(f"股票名称: {stock_name}")
            print(f"{'=' * 80}")

            print(f"\n【总分】: {result['total_score']}/{result['max_score']}")

            # 投资建议
            advice = self.get_investment_advice(result['total_score'])
            print(f"【投资建议】: {advice}")

            print(f"\n【详细得分】:")
            print(f"{'-' * 80}")
            print(f"{'指标':<25} {'得分':<10} {'通过':<8} {'详情'}")
            print(f"{'-' * 80}")

            for key, score_info in result["scores"].items():
                passed_mark = "[PASS]" if score_info["passed"] else "[FAIL]"
                print(f"{score_info['name']:<25} "
                      f"{score_info['score']}/{score_info['max_score']:<6} "
                      f"{passed_mark:<8} {score_info['detail']}")

            print(f"\n{'-' * 80}")
            ideal_status = "是" if result["is_ideal"] else "否"
            print(f"理想情况(现金+短投 > 市值): {ideal_status}")
            print(f"{'=' * 80}\n")

    def export_to_csv(self, results: List[Dict], filepath: str):
        """
        将结果导出到CSV
        """
        export_data = []
        for result in results:
            row = {
                "股票代码": result["stock_code"],
                "股票名称": result["stock_name"],
                "总分": result["total_score"],
                "投资建议": self.get_investment_advice(result["total_score"]),
                "理想情况": "是" if result["is_ideal"] else "否"
            }
            for key, score_info in result["scores"].items():
                row[score_info["name"]] = f"{score_info['score']}/{score_info['max_score']}"
                row[f"{score_info['name']}_详情"] = score_info['detail']
            export_data.append(row)

        df = pd.DataFrame(export_data)
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        print(f"\n结果已导出到: {filepath}")


def run_from_csv(input_path: str, output_path: str = None):
    """
    从CSV文件读取数据并运行评分系统

    Args:
        input_path: 输入CSV文件路径
        output_path: 输出CSV文件路径（默认为输入目录下的"投资评分结果.csv"）
    """
    scorer = ValueInvestmentScorer()

    # 检查输入文件是否存在
    if not os.path.exists(input_path):
        print(f"错误: 输入文件不存在: {input_path}")
        return None

    # 设置默认输出路径
    if output_path is None:
        input_dir = os.path.dirname(input_path)
        output_path = os.path.join(input_dir, "投资评分结果.csv")

    print(f"正在读取数据文件: {input_path}")

    try:
        # 从CSV加载数据
        df = scorer.load_data_from_csv(input_path)
        print(f"成功加载 {len(df)} 条股票数据\n")

        # 计算得分
        results = scorer.calculate_all_stocks(df)

        # 打印结果
        scorer.print_results(results)

        # 导出结果
        scorer.export_to_csv(results, output_path)

        return results

    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
        return None


def main():
    """主函数"""
    # 支持命令行参数
    if len(sys.argv) > 1:
        input_csv = sys.argv[1]
        output_csv = sys.argv[2] if len(sys.argv) > 2 else None
    else:
        # 默认路径：使用当前目录或脚本所在目录的"所需指标.csv"
        script_dir = os.path.dirname(os.path.abspath(__file__))
        default_input = os.path.join(script_dir, "所需指标.csv")
        if os.path.exists(default_input):
            input_csv = default_input
        else:
            # 尝试当前工作目录
            input_csv = "所需指标.csv"
        output_csv = None

    print("=" * 80)
    print("价值投资选股评分系统")
    print("基于本杰明·格雷厄姆价值投资理念")
    print("=" * 80)
    print(f"\n输入文件: {input_csv}")

    # 运行CSV评分
    results = run_from_csv(input_csv, output_csv)

    if results:
        print("\n评分完成!")
    else:
        print("\n评分失败，请检查输入文件格式和数据。")


if __name__ == "__main__":
    main()
