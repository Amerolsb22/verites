export default function NewsCard({ title, description, url, urlToImage, author, publishedAt }) {
  return (
    <div className="bg-white rounded-lg shadow-md overflow-hidden hover:shadow-xl transition duration-300">
      {urlToImage && (
        <img 
          src={urlToImage} 
          alt={title} 
          className="w-full h-48 object-cover"
        />
      )}
      <div className="p-4">
        <h2 className="text-lg font-bold mb-2">{title}</h2>
        {author && (
          <p className="text-sm text-gray-500 mb-1">By {author}</p>
        )}
        {publishedAt && (
          <p className="text-xs text-gray-400 mb-3">
            {new Date(publishedAt).toLocaleDateString()}
          </p>
        )}
        <p className="text-gray-700 mb-4">{description}</p>
        <a 
          href={url} 
          target="_blank" 
          rel="noopener noreferrer" 
          className="text-blue-500 hover:underline text-sm font-semibold"
        >
          Read Full Article →
        </a>
      </div>
    </div>
  );
}
