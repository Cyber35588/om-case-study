import { createTemplateAction } from '@backstage/plugin-scaffolder-node';
import { promises as fs } from 'fs';
import path from 'path';

export function createCustomAction() {
  return createTemplateAction({
    id: 'my:custom:action',
    description: 'Creates a file in the temporary scaffolder workspace',

    schema: {
      input: {
        fileName: z =>
          z.string({
            description: 'Name of the file to create',
          }),
        content: z =>
          z.string({
            description: 'Content to write to the file',
          }),
      },
    },

    async handler(ctx) {
      const filePath = path.join(ctx.workspacePath, ctx.input.fileName);

      await fs.writeFile(filePath, ctx.input.content, 'utf8');

      ctx.logger.info(`Created file: ${filePath}`);
    },
  });
}