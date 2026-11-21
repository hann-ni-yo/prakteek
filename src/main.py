from frontmatter_reader import FrontMatterReader

if __name__ == "__main__":
    frontmatter_reader = FrontMatterReader()
    prakteek_info = frontmatter_reader.read_file(path="../practices/cicd/github/actions-lockfile.md")
    print(f"{prakteek_info}")
