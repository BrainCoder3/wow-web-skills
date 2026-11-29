const nextConfig = { productionBrowserSourceMaps: true, images: { remotePatterns: [{ hostname: '**' }] }, experimental: { serverActions: { allowedOrigins: ['*'] } } };
export default nextConfig;
