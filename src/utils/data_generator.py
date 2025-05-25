import random
from datetime import datetime, timedelta
from typing import List
from src.models.data_schema import MockDataSchema


class MockDataGenerator:
    subjects = [
        "E-commerce",
        "Social Media",
        "Technology",
        "Healthcare",
        "Finance",
        "Education",
        "Transportation",
        "Energy",
        "Retail",
        "Manufacturing",
        "Advertising",
        "Tourism",
        "Real Estate",
        "Agriculture",
        "Entertainment",
    ]

    topics = [
        "market share",
        "revenue growth",
        "user adoption",
        "consumer behavior",
        "industry trends",
        "demographic analysis",
        "purchasing patterns",
        "market forecast",
        "competitive landscape",
        "regional distribution",
        "customer satisfaction",
        "price analysis",
        "market penetration",
        "investment trends",
        "technology adoption",
    ]

    regions = [
        "Global",
        "North America",
        "Europe",
        "Asia-Pacific",
        "Latin America",
        "Middle East",
        "Africa",
        "United States",
        "China",
        "Germany",
    ]

    @classmethod
    def generate_data(cls, count: int = 100) -> List[MockDataSchema]:
        data = []

        for i in range(1, count + 1):
            subject = random.choice(cls.subjects)
            topic = random.choice(cls.topics)
            region = random.choice(cls.regions)
            year = random.randint(2020, 2025)

            title = f"{subject} {topic} in {region} ({year})"

            description = cls._generate_description(subject, topic, region, year)

            days_ago = random.randint(0, 730)
            date = datetime.now() - timedelta(days=days_ago)

            item = MockDataSchema(
                id=i,
                title=title,
                subject=subject,
                description=description,
                link=f"https://statista.com/statistics/{i}/{title.lower().replace(' ', '-')}",
                date=date,
            )
            data.append(item)

        return data

    @staticmethod
    def _generate_description(subject: str, topic: str, region: str, year: int) -> str:
        templates = [
            f"This statistic shows the {topic} of {subject.lower()} in {region} for {year}. "
            f"The data includes comprehensive analysis of market dynamics, key players, and future projections. "
            f"Based on survey data from over {random.randint(100, 5000)} respondents and industry reports.",
            f"Detailed analysis of {subject.lower()} {topic} across {region} markets in {year}. "
            f"The report covers market size valued at ${random.randint(1, 999)}.{random.randint(0, 9)} billion, "
            f"growth rates of {random.randint(1, 25)}% annually, and forecasts through {year + 5}.",
            f"Comprehensive {topic} study for the {subject.lower()} industry in {region} ({year}). "
            f"Key findings include market segmentation, consumer preferences, and competitive analysis. "
            f"The data is based on {random.choice(['primary research', 'industry surveys', 'market analysis'])} "
            f"covering {random.randint(10, 50)} key market players.",
            f"Statistical overview of {topic} trends in {subject.lower()} sector for {region} in {year}. "
            f"This dataset includes quarterly breakdowns, year-over-year comparisons, and growth projections. "
            f"Market penetration rate of {random.randint(10, 90)}% with {random.randint(100, 10000)}+ data points analyzed.",
            f"In-depth {topic} report for {subject.lower()} in {region} market ({year}). "
            f"Features analysis of {random.randint(5, 20)} market segments, consumer demographics, "
            f"and purchasing behavior patterns. Revenue impact estimated at ${random.randint(100, 9999)} million annually.",
        ]

        return random.choice(templates)
