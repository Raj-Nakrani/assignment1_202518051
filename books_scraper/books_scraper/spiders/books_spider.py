import scrapy
from ..items import BookItem


class BooksSpider(scrapy.Spider):
    name = "books"  # Unique name for the spider
    start_urls = [
        'http://books.toscrape.com/',
    ]

    def parse(self, response):
        # This method is called to handle the response downloaded for each request made.
        # We use CSS selectors to find the HTML elements containing the data.
        all_books = response.css('article.product_pod')
        
        for book in all_books:
            # Create an instance of our item
            item = BookItem()
            
            # Extract data using CSS selectors
            title = book.css('h3 a::attr(title)').extract_first()
            price = book.css('p.price_color::text').extract_first()
            availability = book.css('p.availability::text').extract_first()
            rating = book.css('p.star-rating::attr(class)').extract_first()
            image_url = book.css('img::attr(src)').extract_first()
            book_url = book.css('h3 a::attr(href)').extract_first()
            
            # Clean up the data
            if availability:
                availability = availability.strip()
            if rating:
                rating = rating.replace('star-rating ', '')
            if image_url:
                image_url = response.urljoin(image_url)
            if book_url:
                book_url = response.urljoin(book_url)
            
            # Populate the item fields
            item['title'] = title
            item['price'] = price
            item['availability'] = availability
            item['rating'] = rating
            item['image_url'] = image_url
            item['book_url'] = book_url
            
            # Yield the populated item to the Scrapy engine
            yield item
        
        # Find the 'Next' button link and follow it if it exists
        next_page = response.css('li.next a::attr(href)').get()
        if next_page is not None:
            # The 'response.follow' method handles relative URLs automatically
            yield response.follow(next_page, callback=self.parse) 