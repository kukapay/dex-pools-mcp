import os
import json
import httpx
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv
from tabulate import tabulate

# Load environment variables from .env file
load_dotenv()

mcp = FastMCP("DEX Pools MCP")

def get_api_key() -> str:
    api_key = os.getenv("COINGECKO_API_KEY")
    if not api_key:
        raise ValueError("COINGECKO_API_KEY not set in .env file. Please obtain a demo key from coingecko.com and set it in a .env file.")
    return api_key

@mcp.tool()
def get_supported_networks(page: int = 1) -> str:
    """
    Query all supported networks on GeckoTerminal and return a formatted table.

    Args:
        page: Page number for pagination (default: 1)

    Returns:
        Formatted table as a string with columns: id, name
    """
    try:
        api_key = get_api_key()
        url = "https://api.coingecko.com/api/v3/onchain/networks"
        params = {"page": page}
        headers = {"x-cg-demo-api-key": api_key}
        
        response = httpx.get(url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()

        # Process networks data into a table
        table_data = []
        for network in data.get("data", []):
            table_data.append([
                network.get("id", "N/A"),
                network.get("attributes", {}).get("name", "N/A")
            ])

        headers = ["ID", "Name"]
        return tabulate(table_data, headers=headers, tablefmt="grid")
    except Exception as e:
        return f"Error fetching supported networks: {str(e)}"        
        
@mcp.tool()
def get_supported_dexes_by_network(network: str = "eth", page: int = 1) -> str:
    """
    Query all supported DEXes for a specific network on GeckoTerminal and return a formatted table.

    Args:
        network: The network identifier (default: "eth" for Ethereum)
        page: Page number for pagination (default: 1)

    Returns:
        Formatted table as a string with columns: id, name
    """
    try:
        api_key = get_api_key()
        url = f"https://api.coingecko.com/api/v3/onchain/networks/{network}/dexes"
        params = {"page": page}
        headers = {"x-cg-demo-api-key": api_key}
        
        response = httpx.get(url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()

        # Process DEXes data into a table
        table_data = []
        for dex in data.get("data", []):
            table_data.append([
                dex.get("id", "N/A"),
                dex.get("attributes", {}).get("name", "N/A")
            ])

        headers = ["ID", "Name"]
        return tabulate(table_data, headers=headers, tablefmt="grid")
    except Exception as e:
        return f"Error fetching supported DEXes for network {network}: {str(e)}"
    
@mcp.tool()
def get_new_pools(page: int = 1, include: str = "base_token,quote_token,dex,network") -> str:
    """
    Query all the latest pools across all networks on GeckoTerminal and return a formatted table.

    Args:
        page: Page number for pagination (default: 1)
        include: Comma-separated attributes to include (e.g., "base_token,quote_token,dex,network")

    Returns:
        Formatted table as a string with columns: dex, network, name, base_price, reserve_usd, volume_usd_24h, address
    """
    try:
        api_key = get_api_key()
        url = "https://api.coingecko.com/api/v3/onchain/networks/new_pools"
        params = {"page": page, "include": include}
        headers = {"x-cg-demo-api-key": api_key}
        
        response = httpx.get(url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()

        # Process pools data into a table
        table_data = []
        for pool in data.get("data", []):
            attributes = pool.get("attributes", {})
            relationships = pool.get("relationships", {})
            dex = relationships.get("dex", {}).get("data", {}).get("id", "N/A")
            network = relationships.get("network", {}).get("data", {}).get("id", "N/A")
            table_data.append([
                dex,
                network,
                attributes.get("name", "N/A"),
                attributes.get("base_token_price_usd", "N/A"),
                attributes.get("reserve_in_usd", "N/A"),
                attributes.get("volume_usd", {}).get("h24", "N/A"),
                attributes.get("address", "N/A")
            ])

        headers = ["DEX", "Network", "Name", "Base Price (USD)", "Reserve (USD)", "Volume 24h (USD)", "Address"]
        return tabulate(table_data, headers=headers, tablefmt="grid")
    except Exception as e:
        return f"Error fetching new pools: {str(e)}"
        
@mcp.tool()
def get_new_pools_by_network(network: str = "eth", page: int = 1, include: str = "base_token,quote_token,dex,network") -> str:
    """
    Query all the latest pools for a specific network on GeckoTerminal and return a formatted table.

    Args:
        network: The network identifier (default: "eth" for Ethereum)
        page: Page number for pagination (default: 1)
        include: Comma-separated attributes to include (e.g., "base_token,quote_token,dex,network")

    Returns:
        Formatted table as a string with columns: dex, name, base_price_in_quote, reserve_usd, volume_usd_24h, address
    """
    try:
        api_key = get_api_key()
        url = f"https://api.coingecko.com/api/v3/onchain/networks/{network}/new_pools"
        params = {"page": page, "include": include}
        headers = {"x-cg-demo-api-key": api_key}
        
        response = httpx.get(url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()

        # Process pools data into a table
        table_data = []
        for pool in data.get("data", []):
            attributes = pool.get("attributes", {})
            relationships = pool.get("relationships", {})
            dex = relationships.get("dex", {}).get("data", {}).get("id", "N/A")
            table_data.append([
                dex,
                attributes.get("name", "N/A"),
                attributes.get("base_token_price_quote_token", "N/A"),
                attributes.get("reserve_in_usd", "N/A"),
                attributes.get("volume_usd", {}).get("h24", "N/A"),
                attributes.get("address", "N/A")
            ])

        headers = ["DEX", "Name", "Base Price", "Reserve (USD)", "Volume 24h (USD)", "Address"]
        return tabulate(table_data, headers=headers, tablefmt="grid")
    except Exception as e:
        return f"Error fetching new pools for network {network}: {str(e)}"
        
@mcp.tool()
def get_pool_details(network: str, pool_address: str, include: str = "base_token,quote_token,dex,network") -> str:
    """
    Query details for a specific pool on a network.

    Args:
        network: The network identifier (e.g., "eth")
        pool_address: The pool contract address
        include: Comma-separated attributes to include

    Returns:
        JSON string of the pool data
    """
    try:
        api_key = get_api_key()
        url = f"https://api.coingecko.com/api/v3/onchain/networks/{network}/pools/{pool_address}"
        params = {"include": include}
        headers = {"x-cg-demo-api-key": api_key}
        
        response = httpx.get(url, params=params, headers=headers)
        response.raise_for_status()
        return json.dumps(response.json(), indent=2)
    except Exception as e:
        return f"Error fetching pool details: {str(e)}"

@mcp.tool()
def get_trending_pools(page: int = 1, duration: str = "24h", include: str = "base_token,quote_token,dex,network") -> str:
    """
    Query all trending pools across all networks on GeckoTerminal and return a formatted table.

    Args:
        page: Page number for pagination (default: 1)
        duration: Duration to sort trending list by (options: "5m", "1h", "6h", "24h"; default: "24h")
        include: Comma-separated attributes to include (e.g., "base_token,quote_token,dex,network")

    Returns:
        Formatted table as a string with columns: dex, network, name, base_price_in_quote, reserve_usd, volume_usd_24h, address
    """
    try:
        api_key = get_api_key()
        url = "https://api.coingecko.com/api/v3/onchain/networks/trending_pools"
        params = {"page": page, "duration": duration, "include": include}
        headers = {"x-cg-demo-api-key": api_key}
        
        response = httpx.get(url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()

        # Process pools data into a table
        table_data = []
        for pool in data.get("data", []):
            attributes = pool.get("attributes", {})
            relationships = pool.get("relationships", {})
            dex = relationships.get("dex", {}).get("data", {}).get("id", "N/A")
            network = relationships.get("network", {}).get("data", {}).get("id", "N/A")
            table_data.append([
                dex,
                network,
                attributes.get("name", "N/A"),
                attributes.get("base_token_price_quote_token", "N/A"),
                attributes.get("reserve_in_usd", "N/A"),
                attributes.get("volume_usd", {}).get("h24", "N/A"),
                attributes.get("address", "N/A")
            ])

        headers = ["DEX", "Network", "Name", "Base Price in Quote", "Reserve (USD)", "Volume 24h (USD)", "Address"]
        return tabulate(table_data, headers=headers, tablefmt="grid")
    except Exception as e:
        return f"Error fetching trending pools: {str(e)}"
                
@mcp.tool()
def get_trending_pools_by_network(network: str = "eth", page: int = 1, duration: str = "24h", include: str = "base_token,quote_token,dex") -> str:
    """
    Query trending pools for a specific network on GeckoTerminal and return a formatted table.

    Args:
        network: The network identifier (default: "eth" for Ethereum)
        page: Page number for pagination (default: 1)
        duration: Duration to sort trending list by (options: "5m", "1h", "6h", "24h"; default: "24h")
        include: Comma-separated attributes to include (e.g., "base_token,quote_token,dex"; default: "base_token,quote_token,dex")

    Returns:
        Formatted table as a string with columns: dex, name, base_price_in_quote, reserve_usd, volume_usd_24h, address
    """
    try:
        api_key = get_api_key()
        url = f"https://api.coingecko.com/api/v3/onchain/networks/{network}/trending_pools"
        params = {"page": page, "duration": duration, "include": include}
        headers = {"x-cg-demo-api-key": api_key}
        
        response = httpx.get(url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()

        # Process pools data into a table
        table_data = []
        for pool in data.get("data", []):
            attributes = pool.get("attributes", {})
            relationships = pool.get("relationships", {})
            dex_id = relationships.get("dex", {}).get("data", {}).get("id", "N/A")
            table_data.append([
                dex_id,
                attributes.get("name", "N/A"),
                attributes.get("base_token_price_quote_token", "N/A"),
                attributes.get("reserve_in_usd", "N/A"),
                attributes.get("volume_usd", {}).get("h24", "N/A"),
                attributes.get("address", "N/A")
            ])

        headers = ["DEX", "Name", "Base Price in Quote", "Reserve (USD)", "Volume 24h (USD)", "Address"]
        return tabulate(table_data, headers=headers, tablefmt="grid")
    except Exception as e:
        return f"Error fetching trending pools for network {network}: {str(e)}"
                
@mcp.tool()
def get_top_pools_by_network(network: str = "eth", page: int = 1, sort: str = "h24_tx_count_desc", include: str = "base_token,quote_token,dex") -> str:
    """
    Query top pools for a specific network on GeckoTerminal and return a formatted table.

    Args:
        network: The network identifier (default: "eth" for Ethereum)
        page: Page number for pagination (default: 1)
        sort: Sort pools by field (options: "h24_tx_count_desc", "h24_volume_usd_desc"; default: "h24_tx_count_desc")
        include: Comma-separated attributes to include (e.g., "base_token,quote_token,dex"; default: "base_token,quote_token,dex")

    Returns:
        Formatted table as a string with columns: dex, name, base_price_in_quote, reserve_usd, volume_usd_24h, address
    """
    try:
        api_key = get_api_key()
        url = f"https://api.coingecko.com/api/v3/onchain/networks/{network}/pools"
        params = {"page": page, "sort": sort, "include": include}
        headers = {"x-cg-demo-api-key": api_key}
        
        response = httpx.get(url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()

        # Process pools data into a table
        table_data = []
        for pool in data.get("data", []):
            attributes = pool.get("attributes", {})
            relationships = pool.get("relationships", {})
            dex_id = relationships.get("dex", {}).get("data", {}).get("id", "N/A")
            table_data.append([
                dex_id,
                attributes.get("name", "N/A"),
                attributes.get("base_token_price_quote_token", "N/A"),
                attributes.get("reserve_in_usd", "N/A"),
                attributes.get("volume_usd", {}).get("h24", "N/A"),
                attributes.get("address", "N/A")
            ])

        headers = ["DEX", "Name", "Base Price in Quote", "Reserve (USD)", "Volume 24h (USD)", "Address"]
        return tabulate(table_data, headers=headers, tablefmt="grid")
    except Exception as e:
        return f"Error fetching top pools for network {network}: {str(e)}"
        
@mcp.tool()
def get_top_pools_by_dex(network: str = "eth", dex: str = "sushiswap", page: int = 1, sort: str = "h24_tx_count_desc", include: str = "base_token,quote_token,dex") -> str:
    """
    Query top pools for a specific network and DEX on GeckoTerminal and return a formatted table.

    Args:
        network: The network identifier (default: "eth" for Ethereum)
        dex: The DEX identifier (default: "sushiswap")
        page: Page number for pagination (default: 1)
        sort: Sort pools by field (options: "h24_tx_count_desc", "h24_volume_usd_desc"; default: "h24_tx_count_desc")
        include: Comma-separated attributes to include (e.g., "base_token,quote_token,dex"; default: "base_token,quote_token,dex")

    Returns:
        Formatted table as a string with columns: dex, name, base_price_in_quote, reserve_usd, volume_usd_24h, address
    """
    try:
        api_key = get_api_key()
        url = f"https://api.coingecko.com/api/v3/onchain/networks/{network}/dexes/{dex}/pools"
        params = {"page": page, "sort": sort, "include": include}
        headers = {"x-cg-demo-api-key": api_key}
        
        response = httpx.get(url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()

        # Process pools data into a table
        table_data = []
        for pool in data.get("data", []):
            attributes = pool.get("attributes", {})
            relationships = pool.get("relationships", {})
            dex_id = relationships.get("dex", {}).get("data", {}).get("id", "N/A")
            table_data.append([
                dex_id,
                attributes.get("name", "N/A"),
                attributes.get("base_token_price_quote_token", "N/A"),
                attributes.get("reserve_in_usd", "N/A"),
                attributes.get("volume_usd", {}).get("h24", "N/A"),
                attributes.get("address", "N/A")
            ])

        headers = ["Name", "Base Price in Quote", "Reserve (USD)", "Volume 24h (USD)", "Address"]
        return tabulate(table_data, headers=headers, tablefmt="grid")
    except Exception as e:
        return f"Error fetching top pools for network {network} and DEX {dex}: {str(e)}"
        
@mcp.tool()
def search_pools(query: str = "weth", network: str = "eth", page: int = 1, include: str = "base_token,quote_token,dex") -> str:
    """
    Search for pools on a specific network on GeckoTerminal and return a formatted table.

    Args:
        query: Search query (default: "weth")
        network: The network identifier (default: "eth" for Ethereum)
        page: Page number for pagination (default: 1)
        include: Comma-separated attributes to include (e.g., "base_token,quote_token,dex"; default: "base_token,quote_token,dex")

    Returns:
        Formatted table as a string with columns: dex, name, base_price_in_quote, reserve_usd, volume_usd_24h, address
    """
    try:
        api_key = get_api_key()
        url = "https://api.coingecko.com/api/v3/onchain/search/pools"
        params = {"query": query, "network": network, "page": page, "include": include}
        headers = {"x-cg-demo-api-key": api_key}
        
        response = httpx.get(url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()

        # Process pools data into a table
        table_data = []
        for pool in data.get("data", []):
            attributes = pool.get("attributes", {})
            relationships = pool.get("relationships", {})
            dex_id = relationships.get("dex", {}).get("data", {}).get("id", "N/A")
            table_data.append([
                dex_id,
                attributes.get("name", "N/A"),
                attributes.get("base_token_price_quote_token", "N/A"),
                attributes.get("reserve_in_usd", "N/A"),
                attributes.get("volume_usd", {}).get("h24", "N/A"),
                attributes.get("address", "N/A")
            ])

        headers = ["DEX", "Name", "Base Price in Quote", "Reserve (USD)", "Volume 24h (USD)", "Address"]
        return tabulate(table_data, headers=headers, tablefmt="grid")
    except Exception as e:
        return f"Error searching pools for query '{query}' on network {network}: {str(e)}"
        
if __name__ == "__main__":
    mcp.run()
