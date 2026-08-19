# Use a lightweight Node.js image
FROM node:20-alpine

# Set the working directory
WORKDIR /app

# Install dependencies first (leverages Docker cache)
COPY package.json package-lock.json ./
RUN npm install

# Copy the rest of the Next.js source code
COPY . .

# Build the Next.js application for production
RUN npm run build

# Expose the Next.js port
EXPOSE 3000

# Start the Next.js server
CMD ["npm", "start"]