---
title: "Generative UI"
chapter: "Agentic UI Frameworks"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "504–505"
file_path: "book/05_agentic_ai/12_agentic_ui_frameworks/05_generative_ui.md"
tags: []
---
## **26.5 Generative UI**

## **The Generative UI Concept**

Traditional LLM interfaces render model outputs as text or markdown. _Generative UI_ inverts this: the model’s tool calls _generate_ UI components. The model decides not just _what_ to say, but _how_ to present it—as a chart, a form, a map, a calendar widget—based on the content type and user intent.

Generative UI represents a fundamental shift in the relationship between LLMs and interfaces. Rather than the developer pre-specifying all possible UI states, the model dynamically selects and parameterizes UI components appropriate to the current context.



## **26.5.1 React Server Components for Dynamic Interfaces**

The Vercel AI SDK’s RSC (React Server Components10) integration is the most mature implementation of generative UI. The architecture works as follows:

1. The user sends a message to a Next.js11 server action.

2. The server calls the LLM with a set of tools, each associated with a React component.

3. When the LLM calls a tool (e.g., `show_weather` ), the server renders the corresponding React component with the tool’s output as props.

4. The rendered component is streamed to the client as a React Server Component, appearing inline in the chat.

```
//app/actions.tsx(ServerAction)
import{streamUI}from’ai/rsc’;
import{openai}from’@ai -sdk/openai ’;
import{WeatherCard}from’@/components/WeatherCard ’;
import{StockChart}from’@/components/StockChart ’;
exportasyncfunctionchat(userMessage:string){
constresult=awaitstreamUI ({
model:openai(’gpt -4o’),
messages:[{role:’user ’,content:userMessage}],
tools:{
show_weather:{
description:’Displaycurrentweatherforalocation ’,
parameters:z.object ({
location:z.string (),
unit:z.enum ([’celsius ’,’fahrenheit ’]),
}),
//ToolresultrenderedasaReactcomponent
generate:async({location ,unit})=>{
constdata=awaitfetchWeather(location ,unit);
return<WeatherCarddata ={ data}/>;
},
},
show_stock:{
description:’Displaystockpricechart ’,
parameters:z.object ({ticker:z.string ()}),
generate:async({ticker})=>{
constdata=awaitfetchStockData (ticker);
return<StockChartticker ={ ticker}data ={ data}/>;
},
},
},
});
returnresult.value;
}
```

**Listing 26.2:** Generative UI with Vercel AI SDK RSC (TypeScript)

## **26.5.2 Adaptive Interfaces Based on Content Type**

Generative UI enables interfaces that adapt to the nature of the content being presented:

- **Tabular data** _→_ sortable, filterable data table with export options.

- **Geographic data** _→_ interactive map with markers and layers.

- **Time series** _→_ zoomable line chart with annotations.



- **Code** _→_ syntax-highlighted editor with run button.

- **Documents** _→_ formatted document viewer with annotation tools.

- **Forms/structured input** _→_ dynamically generated form fields.

The model acts as a _UI orchestrator_ , selecting the most appropriate presentation for each piece of information. This reduces the need for developers to anticipate every possible output type and pre-build corresponding components.

## **Limits of Generative UI**

How much UI generation should be delegated to the model? Fully model-driven UI risks inconsistency, accessibility failures, and security vulnerabilities (e.g., a model generating a form that submits data to an unexpected endpoint). In practice, generative UI works best when the model selects from a _curated library_ of pre-built, accessible, and secure components rather than generating arbitrary HTML or JSX.
