#!/usr/bin/env python3
# Copyright (c) 2024 The Bitcoin Core developers
# Distributed under the MIT software license, see the accompanying
# file COPYING or http://www.opensource.org/licenses/mit-license.php.
"""Test bitcoin-cli wallet selection with multiple loaded wallets."""

from test_framework.blocktools import COINBASE_MATURITY
from test_framework.test_framework import BitcoinTestFramework
from test_framework.util import (
    assert_equal,
    assert_greater_than,
)


class MultiWalletTest(BitcoinTestFramework):
    def set_test_params(self):
        self.num_nodes = 1
        self.setup_clean_chain = True

    def skip_test_if_missing_module(self):
        self.skip_if_no_wallet()
        self.skip_if_no_cli()

    def run_test(self):
        self.log.info("Create two wallets")
        self.nodes[0].createwallet("wallet_a")
        self.nodes[0].createwallet("wallet_b")
        
        wallet_a = self.nodes[0].get_wallet_rpc("wallet_a")
        address_a = wallet_a.getnewaddress()

        self.log.info("Generate regtest funds to wallet_a")
        self.generatetoaddress(
            self.nodes[0],
            COINBASE_MATURITY + 1,
            address_a,
        )

        self.log.info("Check funded wallet through bitcoin-cli")
        wallet_a_balances = self.nodes[0].cli(
            "-rpcwallet=wallet_a"
        ).getbalances()
        assert_greater_than(wallet_a_balances["mine"]["trusted"], 0)

        self.log.info("Check unfunded wallet through bitcoin-cli")
        wallet_b_balances = self.nodes[0].cli(
            "-rpcwallet=wallet_b"
        ).getbalances()
        assert_equal(wallet_b_balances["mine"]["trusted"], 0)


if __name__ == '__main__':
    MultiWalletTest(__file__).main()