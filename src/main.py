from frontmatter_reader import FrontMatterReader
from prakteek_rule_finder import PrakteekRuleDiskFinder

if __name__ == "__main__":
    prakteek_rule_finder = PrakteekRuleDiskFinder(frontmatter_reader=FrontMatterReader())
    rules = prakteek_rule_finder.find_prakteek_rules(location="../practices/")
    print(f"{rules}")
